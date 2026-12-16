
import allure
import pytest

from sqlalchemy.orm import Session

from db_models.accounts import AccountTransactionTemplate
from utils.data_generator import DataGenerator


@allure.epic("Банковские транзакции")
@allure.feature("Переводы между счетами")
@allure.story("Недостаточно средств для перевода")
@allure.title("Отклонение перевода при недостаточном балансе")
@allure.description(
    "Проверяем, что перевод суммы 1200 при балансе 1000 "
    "отклоняется, а деньги остаются на исходных счетах."
)
@allure.severity(allure.severity_level.CRITICAL)
def test_accounts_transaction_template(db_session: Session):

    with allure.step("Создаём тестовые счета Stan и Bob"):
        stan = AccountTransactionTemplate(
            user=f"Stan_{DataGenerator.generate_random_int(10)}",
            balance=1000
        )

        bob = AccountTransactionTemplate(
            user=f"Bob_{DataGenerator.generate_random_int(10)}",
            balance=500
        )

        db_session.add_all([stan, bob])
        db_session.commit()

    @allure.step("Попытка перевода {amount} между счетами")
    def transfer_money(session, from_account, to_account, amount):
        from_account = session.query(
            AccountTransactionTemplate
        ).filter_by(user=from_account).one()

        to_account = session.query(
            AccountTransactionTemplate
        ).filter_by(user=to_account).one()

        if from_account.balance < amount:
            raise ValueError("Недостаточно средств на счете")

        from_account.balance -= amount
        to_account.balance += amount

        session.commit()

    try:
        with allure.step("Проверяем начальные балансы"):
            assert stan.balance == 1000
            assert bob.balance == 500

        with allure.step("Проверяем отказ в переводе 1200"):
            with pytest.raises(
                ValueError,
                match="Недостаточно средств на счете"
            ):
                transfer_money(
                    db_session,
                    from_account=stan.user,
                    to_account=bob.user,
                    amount=1200
                )

        with allure.step("Проверяем, что балансы не изменились"):
            db_session.refresh(stan)
            db_session.refresh(bob)

            assert stan.balance == 1000
            assert bob.balance == 500

    finally:
        with allure.step("Удаляем тестовые счета"):
            db_session.rollback()
            db_session.delete(stan)
            db_session.delete(bob)
            db_session.commit()
