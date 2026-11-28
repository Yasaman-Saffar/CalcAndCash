from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from decimal import Decimal
from threading import Barrier
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.messages import get_messages
from django.db import close_old_connections, connections
from django.test import Client, TransactionTestCase, skipUnlessDBFeature
from django.urls import reverse

from bank.models import BankAccount, DifficultyLevel, GroupQuestion, Question
from timer.models import TimeControl

from .models import ContestGroup, GroupActivity, GroupActions
from .views.views_user import GroupSolveQuestions


class GroupQuestionRewardTests(TransactionTestCase):
    def setUp(self):
        self.group = ContestGroup.objects.create(name="Geometry")
        self.account = BankAccount.new_bank_account(self.group)
        self.player = self.create_player("09129990101", "geometry", self.group)
        self.client.force_login(self.player)

        TimeControl.objects.create(duration=timedelta(hours=1)).start()
        level = DifficultyLevel.objects.create(
            difficulty="Intermediate", level_buy_price=100, level_reward_price=250
        )
        question = Question.objects.create(
            difficulty=level, number=1, question_prompt="What is 2 + 2?", answer="4"
        )
        self.owned_question = GroupQuestion.objects.create(
            account=self.account,
            question=question,
            buy_from=BankAccount.objects.create(is_bank=True),
            paid_amount=100,
        )
        self.solve_url = reverse("group-question", args=[self.owned_question.pk])
        self.questions_url = reverse("group-questions")

    def create_player(self, phone, username, group):
        user = get_user_model().objects.create_user(
            phone, "local-test-password", phone_verified=True
        )
        user.profile.profile_username = username
        user.profile.save(update_fields=["profile_username"])
        group.add_member(user.profile, is_leader=True)
        return user

    def assert_reward_state(self, credited):
        self.account.refresh_from_db()
        self.owned_question.refresh_from_db()
        expected = Decimal("1250") if credited else Decimal("1000")
        self.assertEqual(self.account.bank_balance, expected)
        self.assertEqual(self.account.total_assets, expected)
        self.assertEqual(self.owned_question.is_solved, credited)
        self.assertEqual(self.owned_question.receive_reward_time is not None, credited)
        self.assertEqual(
            GroupActivity.objects.filter(
                group=self.group, action=GroupActions.SOLVE_QUESTION
            ).count(),
            int(credited),
        )

    def test_correct_answer_credits_reward(self):
        response = self.client.post(self.solve_url, {"group_answer": "4"})

        self.assertRedirects(response, self.questions_url, fetch_redirect_response=False)
        self.assert_reward_state(credited=True)
        self.assertEqual(self.owned_question.group_answer, "4")

    def test_repeated_submission_preserves_reward_answer_and_timestamp(self):
        self.client.post(self.solve_url, {"group_answer": "4"})
        self.assert_reward_state(credited=True)
        reward_time = self.owned_question.receive_reward_time

        for answer in ("4", "5"):
            with self.subTest(answer=answer):
                response = self.client.post(self.solve_url, {"group_answer": answer})
                self.assertRedirects(
                    response, self.questions_url, fetch_redirect_response=False
                )
                self.assert_reward_state(credited=True)
                self.assertEqual(self.owned_question.group_answer, "4")
                self.assertEqual(self.owned_question.receive_reward_time, reward_time)

    @skipUnlessDBFeature("has_select_for_update_of")
    def test_concurrent_correct_submissions_credit_once(self):
        before_lock = Barrier(2, timeout=10)
        form_valid = GroupSolveQuestions.form_valid

        def synchronize_submissions(view, form):
            # Both requests have loaded and validated the unsolved question.
            before_lock.wait()
            return form_valid(view, form)

        def submit():
            close_old_connections()
            try:
                client = Client()
                client.force_login(self.player)
                response = client.post(self.solve_url, {"group_answer": "4"})
                return response.status_code, response.url
            finally:
                connections.close_all()

        with patch.object(GroupSolveQuestions, "form_valid", synchronize_submissions):
            with ThreadPoolExecutor(max_workers=2) as executor:
                first = executor.submit(submit)
                second = executor.submit(submit)
                self.assertEqual(first.result(timeout=20), (302, self.questions_url))
                self.assertEqual(second.result(timeout=20), (302, self.questions_url))

        self.assert_reward_state(credited=True)
        self.assertEqual(self.owned_question.group_answer, "4")

    def test_invalid_answers_do_not_credit_and_later_correct_answer_does(self):
        for answer, error in (
            ("5", "Your answer was wrong. Please try again."),
            ("", "You must enter an answer first."),
        ):
            with self.subTest(answer=answer):
                response = self.client.post(self.solve_url, {"group_answer": answer})
                self.assertRedirects(
                    response, self.solve_url, fetch_redirect_response=False
                )
                self.assertIn(
                    error, [str(message) for message in get_messages(response.wsgi_request)]
                )
                self.assert_reward_state(credited=False)
                self.assertEqual(self.owned_question.group_answer, answer)

        self.client.post(self.solve_url, {"group_answer": "4"})
        self.assert_reward_state(credited=True)

    def test_other_group_cannot_submit_answer(self):
        other_group = ContestGroup.objects.create(name="Algebra")
        other_account = BankAccount.new_bank_account(other_group)
        other_player = self.create_player("09129990102", "algebra", other_group)
        self.client.force_login(other_player)

        response = self.client.post(self.solve_url, {"group_answer": "4"})

        self.assertEqual(response.status_code, 404)
        self.assert_reward_state(credited=False)
        self.assertEqual(self.owned_question.group_answer, "")
        other_account.refresh_from_db()
        self.assertEqual(other_account.bank_balance, Decimal("1000"))

    def test_guest_cannot_submit_answer(self):
        response = Client().post(self.solve_url, {"group_answer": "4"})

        self.assertRedirects(response, reverse("home"), fetch_redirect_response=False)
        self.assert_reward_state(credited=False)
        self.assertEqual(self.owned_question.group_answer, "")

    def test_inactive_question_cannot_be_answered(self):
        self.owned_question.is_active = False
        self.owned_question.save(update_fields=["is_active"])

        response = self.client.post(self.solve_url, {"group_answer": "4"})

        self.assertEqual(response.status_code, 404)
        self.assert_reward_state(credited=False)
        self.assertEqual(self.owned_question.group_answer, "")
