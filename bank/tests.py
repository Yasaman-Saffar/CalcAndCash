from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase, TransactionTestCase
from django.urls import reverse

from groups.models import ContestGroup
from timer.models import TimeControl
from timer.services import execute_event

from .models import BankAccount, Event, GroupItem, Item, ItemAction, ItemTransaction


class ItemPurchaseInflationTests(TestCase):
    def setUp(self):
        player = get_user_model().objects.create_user(
            "09129990103", "local-test-password", phone_verified=True
        )
        player.profile.profile_username = "asset-buyer"
        player.profile.save(update_fields=["profile_username"])
        group = ContestGroup.objects.create(name="Asset buyers")
        group.add_member(player.profile, is_leader=True)
        self.account = BankAccount.new_bank_account(group)
        self.client.force_login(player)

        self.timer = TimeControl.objects.create(duration=timedelta(hours=1))
        self.timer.start()
        self.item = Item.objects.create(
            name="Calculator", base_price=Decimal("25.50"), current_price=Decimal("25.50")
        )

    def assert_purchase(self, price, inflation_round_id):
        response = self.client.post(reverse("buy-item", args=[self.item.pk]))

        self.assertRedirects(response, reverse("items-user"), fetch_redirect_response=False)
        ownership = GroupItem.objects.get(item=self.item)
        self.assertEqual(ownership.account_id, self.account.pk)

        purchase = ItemTransaction.objects.get(item=ownership)
        self.assertEqual(purchase.account_id, self.account.pk)
        self.assertEqual(purchase.action, ItemAction.BUY)
        self.assertEqual(purchase.paid_amount, price)
        self.assertEqual(purchase.inflation_round_id, inflation_round_id)

        self.account.refresh_from_db()
        self.assertEqual(self.account.bank_balance, Decimal("1000.00") - price)
        self.assertEqual(self.account.all_items_amounts, price)
        self.assertEqual(self.account.total_assets, Decimal("1000.00"))

    def test_purchase_before_first_inflation_has_no_round(self):
        self.assertIsNone(self.timer.current_inflation_id)
        self.assert_purchase(Decimal("25.50"), inflation_round_id=None)

    @patch("bank.services.economy_engine.inflation_announcement")
    @patch("realtime.notif_services.notif_handling.send_notification_task.delay")
    def test_purchase_after_inflation_uses_updated_price_and_round(
        self, _send_notification, _announce_inflation
    ):
        event = Event.objects.create(
            type="inflation", rate=10, apply_time=timedelta(minutes=1)
        )
        execute_event(event)
        self.timer.refresh_from_db()
        self.item.refresh_from_db()
        self.assertEqual(self.timer.current_inflation_id, event.pk)
        self.assertEqual(self.item.current_price, Decimal("28.05"))
        self.assert_purchase(Decimal("28.05"), inflation_round_id=event.pk)


class ItemTransactionMigrationTests(TransactionTestCase):
    def test_upgrade_preserves_existing_transactions_and_allows_null(self):
        old_target = [("bank", "0001_initial")]
        new_target = [("bank", "0002_alter_itemtransaction_inflation_round")]
        self.addCleanup(lambda: MigrationExecutor(connection).migrate(new_target))

        executor = MigrationExecutor(connection)
        executor.migrate(old_target)
        old_apps = executor.loader.project_state(old_target).apps
        account = old_apps.get_model("bank", "BankAccount").objects.create()
        event = old_apps.get_model("bank", "Event").objects.create(
            type="inflation", rate=10, apply_time=timedelta(minutes=1)
        )
        item = old_apps.get_model("bank", "Item").objects.create(
            name="Calculator", base_price=25, current_price=Decimal("27.50")
        )
        ownership = old_apps.get_model("bank", "GroupItem").objects.create(
            account=account, item=item, paid_amount=28
        )
        old_transactions = old_apps.get_model("bank", "ItemTransaction").objects
        purchase = old_transactions.create(
            account=account, item=ownership, inflation_round=event,
            paid_amount=Decimal("27.50"),
        )
        snapshot = old_transactions.values().get(pk=purchase.pk)
        with self.assertRaises(IntegrityError), transaction.atomic():
            old_transactions.create(
                account=account, item=ownership, paid_amount=Decimal("25.00")
            )

        executor = MigrationExecutor(connection)
        executor.migrate(new_target)
        new_apps = executor.loader.project_state(new_target).apps
        transactions = new_apps.get_model("bank", "ItemTransaction").objects

        self.assertEqual(transactions.values().get(pk=purchase.pk), snapshot)
        new_purchase = transactions.create(
            account_id=account.pk, item_id=ownership.pk, paid_amount=Decimal("25.00")
        )
        new_purchase.refresh_from_db()
        self.assertIsNone(new_purchase.inflation_round_id)
        self.assertEqual(transactions.count(), 2)
