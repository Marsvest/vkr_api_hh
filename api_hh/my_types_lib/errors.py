from logging import Logger
from typing import Any
from httpx import ConnectTimeout, HTTPStatusError, RequestError, Response

from api_hh.logger_config import logger_config

error_descriptions: dict[str, dict[str, str]] = {
    # 400 ошибки
    "invalid_request": {
        "account not found": "Ошибка может возникнуть, если передана неправильная пара client_id и client_secret",
        "account is locked": "Пользовательский аккаунт заблокирован. Пользователь должен обратиться в службу поддержки сайта",
        "password invalidated": "Пароль от пользовательского аккаунта устарел. Пользователь должен восстановить пароль на сайте https://hh.ru",
        "login not verified": "Пользовательский аккаунт не подтвержден. Пользователь должен обратиться в службу поддержки сайта",
        "bad redirect url": "Передан неправильный redirect_url",
        "token is empty": "Не передан refresh_token",
        "token not found": "Передан не правильный refresh_token",
        "code not found": "Переданный authorization_code не найден",
    },
    "invalid_client": {
        "client_id or client_secret not found": "Ошибка может возникнуть в случае, если данный client_id не найден или был удален, передан неправильный client_secret"
    },
    "invalid_grant": {
        "token has already been refreshed": "Ошибка возникает при попытке воспользоваться refresh-токеном второй раз",
        "token not expired": "Ошибка возникает при попытке обновить действующий access-токен. access-токен можно обновлять только после того, как он истек. PS: МОЖЕТ БЫТЬ ТАК ЧТО ИЗНАЧАЛЬНО НЕПРАВИЛЬНО ЗАДАН ACCESS_TOKEN У MANAGER",
        "token was revoked": "Токен был отозван. Например, токен отзывается, если время действия пароля истекло",
        "bad token": "Передано неправильное значение токена",
        "code has already been used": "authorization_code уже был использован (его можно использовать только один раз)",
        "code expired": "authorization_code истек",
        "code was revoke": "authorization_code был отозван (это происходит, если время действия пароля истекло)",
        "token deactivated": "Токен был деактивирован. Токен деактивируется после того, как пользователь сменил пароль",
    },
    "unsupported_grant_type": {
        "unsupported grant_type": "Возникает, если передать неправильное значение в поле grant_type"
    },
    "bad_user_agent": {
        "unset": "заголовок User-Agent не передан",
        "blacklisted": "значение User-Agent в чёрном списке",
    },
    # 403 ошибки
    "oauth": {
        "bad_authorization": "токен авторизации не существует или не валидный",
        "token_expired": "время жизни access_token завершилось, необходимо выполнить обновление access_token",
        "token_revoked": "токен отозван пользователем, необходимо запросить новую авторизацию",
        "application_not_found": "ваше приложение было удалено",
        "user_auth_expected": "выполняется запрос с авторизацией приложения, для выполнения которого необходима авторизация пользователя",
    },
    "api_access_payment": {
        "action_must_be_payed": "запрос платного метода при отсутствии оплаченного доступа"
    },
    "forbidden": {
        "app token refresh too early": "Возникает, если запрашивать token приложения чаще чем раз в пять минут"
    },
}


def format_error(exp: Exception) -> Exception:
    """Формирование подробной ошибки с учетом специфических кодов

    Args:
        exp (Exception): Ошибка

    Returns:
        Exception: Конкертная ошибка
    """
    logger: Logger = logger_config

    if isinstance(exp, ConnectTimeout):
        error_msg: str = f"CONNECTION TIMEOUT ERROR: {exp}"
        logger.error(msg=error_msg)
        raise Exception(error_msg)

    elif isinstance(exp, HTTPStatusError):
        response: Response = exp.response
        status_code: int = response.status_code

        try:
            error_json: dict[str, Any] = response.json()
            error_error: str = error_json.get("error", "")
            error_description: str = error_json.get("error_description", "")
            error_errors: Any = error_json.get("errors", "")
            error_type: str = ""
            error_value: str = ""

            for error in error_errors:
                error_type = error.get("type", "")
                error_value = error.get("value", "")

        except Exception:
            error_error = ""
            error_description = ""
            error_errors = ""
            error_type = ""
            error_value = ""

        msg: str = f"Ошибка {status_code} - {exp.request}: "
        if (
            error_error in error_descriptions
            and error_description in error_descriptions[error_error]
        ):
            description = error_descriptions[error_error][error_description]
            msg = f"{msg}{error_error} - {error_description} - {description}"
        elif (
            error_type in error_descriptions
            and error_value in error_descriptions[error_type]
        ):
            description: str = error_descriptions[error_type][error_value]
            msg = f"{msg}{error_type} - {error_value} - {description}"
        else:
            msg = f"{msg}{error_errors}"

        # logger.error(msg)
        raise Exception(msg)

    elif isinstance(exp, RequestError):
        error_msg = f"Request error: {str(object=exp)}"
        logger.error(msg=error_msg)
        raise Exception(error_msg)

    else:
        error_msg = f"Unexpected error: {str(object=exp)}"
        logger.error(msg=error_msg)
        raise Exception(error_msg)
