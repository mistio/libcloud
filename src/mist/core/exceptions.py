from mist.io.exceptions import BaseError
from mist.io.exceptions import UnauthorizedError
from mist.io.exceptions import ServiceUnavailableError
from mist.io.exceptions import NotFoundError


# PAYMENT REQUIRED (translated as 402 in views)
class PaymentRequiredError(BaseError):
    msg = "Payment required"


# UNAUTHORIZED (translated as 401 in views)
class UserUnauthorizedError(UnauthorizedError):
    msg = "User not authenticated. Please log in"


class AdminUnauthorizedError(UserUnauthorizedError):
    msg = "User is not authorized as an administrator"


class MonitorServerUnavailableError(ServiceUnavailableError):
    msg = "Couldn't connect to monitor server"


# NOT FOUND (translated as 404 in views)
class UserNotFoundError(NotFoundError):
    msg = "Couldn't find user"


class MonDataNotFoundError(NotFoundError):
    msg = "Stats not found"

class RuleNotFoundError(NotFoundError, KeyError):
    msg = "Rule not found"
