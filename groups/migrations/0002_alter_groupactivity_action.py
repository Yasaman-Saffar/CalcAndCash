from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("groups", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="groupactivity",
            name="action",
            field=models.CharField(
                choices=[
                    ("add_group", "Add group"),
                    ("delete_group", "Delete group"),
                    ("change_setting", "Change setting"),
                    ("invite_member", "Invite member"),
                    ("invitation_accepted", "Invitation Accepted"),
                    ("invitation_rejected", "Invitation Rejected"),
                    ("remove_member", "Remove member"),
                    ("promote_member", "Promote member"),
                    ("buy_question", "Buy question"),
                    ("solve_question", "Solve question"),
                    ("trade_question_sell", "Trade question-Sold"),
                    ("trade_question_buy", "Trade question-Bought"),
                    ("buy_item", "Buy item"),
                    ("sell_item", "Sell item"),
                ],
                max_length=50,
            ),
        ),
    ]
