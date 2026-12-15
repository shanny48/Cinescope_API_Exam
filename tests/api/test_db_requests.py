
def test_db_requests(db_helper, created_test_user):

    # Проверяем, что пользователь существует в БД
    user_from_db = db_helper.get_user_by_id(
        created_test_user.id
    )

    assert user_from_db == created_test_user

    # Проверяем поиск пользователя по email
    assert db_helper.user_exists_by_email(
        created_test_user.email
    )
