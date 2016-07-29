from mist.io.exceptions import MistError
from mist.io.exceptions import BadRequestError
from mist.io.exceptions import RequiredParameterMissingError
from mist.io.exceptions import KeyParameterMissingError
from mist.io.exceptions import KeyValidationError
from mist.io.exceptions import UnauthorizedError
from mist.io.exceptions import CloudUnauthorizedError
from mist.io.exceptions import MachineUnauthorizedError
from mist.io.exceptions import ForbiddenError
from mist.io.exceptions import NotFoundError
from mist.io.exceptions import CloudNotFoundError
from mist.io.exceptions import KeyNotFoundError
from mist.io.exceptions import MachineNotFoundError
from mist.io.exceptions import MethodNotAllowedError
from mist.io.exceptions import ConflictError
from mist.io.exceptions import CloudExistsError
from mist.io.exceptions import KeyExistsError
from mist.io.exceptions import InternalServerError
from mist.io.exceptions import MachineCreationError
from mist.io.exceptions import SSLError
from mist.io.exceptions import ServiceUnavailableError
from mist.io.exceptions import CloudUnavailableError
from mist.io.exceptions import PaymentRequiredError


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


class ScriptNotFoundError(NotFoundError):
    msg = "Script not found"


class ScriptFormatError(MistError):
    msg = "Script was not formatted properly"


# FORBIDDEN (translated as 403 in views)
class LoginThrottledError(ForbiddenError):
    msg = "Maximum number of failed login attempts reached"


# CONFLICT (translated as 409 in views)
class ScriptNameExistsError(ConflictError):
    msg = "Script name exists"


# REDIRET (translated as 302 in views)
class RedirectError(MistError):
    """Redirection exception

    This is used exclusively in views to send a 302 HTTP redirection.

    """
    msg = "Redirecting user to login"

    def __init__(self, url=''):
        super(RedirectError, self).__init__(url)
        self.url = url


class OpenIdServiceNotFoundError(NotFoundError):
    msg = "OpenID service was not found"


class SREGNotSupportedError(ServiceUnavailableError):
    msg = "OpenID provider does not support sreg"


class AXNotSupportedError(ServiceUnavailableError):
    msg = "OpenID provider does not support ax"


class PAPENotSupportedError(ServiceUnavailableError):
    msg = "OpenID provider does not support pape"


class UnknownOpenIdError(NotFoundError):
    mag = "No user with such open id url"


class ClaimedIdOpenIdMismatchError(NotFoundError):
    msg = "Claimed id and Open id do not match"


class OpenIdDuplicateNonceError(ValueError):
    msg = "Nonce returned by provider has been found again. Aborting!"


class OpenIdFaillure(UnauthorizedError):
    msg = "OpenId verification failed"


class SocialAuthUserNotFound(NotFoundError):
    msg = 'Social Auth User not found'


# UNAUTHORIZED (translated as 401 in views)
class PeriodicTaskAuthorizationFailure(UnauthorizedError):
    msg = "You are not authorised to view the cronjob entry"


# NOT FOUND (translated as 404 in views)
class PeriodicTaskNotFound(NotFoundError):
    msg = "Couldn't find task"


# CONFLICT (translated as 409 in views)
class CronjobNameExistsError(ConflictError):
    msg = "Cronjob name exists"


class CronjobOperationError(BadRequestError):
    msg = "Attempt to update a document not yet saved"


class InvalidCron(BadRequestError):
    msg ="Cron is not valid"


class CronjobForbidden(ForbiddenError):
    msg = "Cronjob is only for personal context, coming soon for org!"


class InvalidApiToken(MistError):
    msg = 'Api Token is not valid'


class OrganizationNotFound(NotFoundError):
    msg = 'Organization not found'


class OrganizationNameExistsError(ConflictError):
    msg = 'Organization name exists'


class OrganizationOperationError(BadRequestError):
    msg = "Attempt to update a document not yet saved"


# UNAUTHORIZED (translated as 401 in views)
class OrganizationAuthorizationFailure(UnauthorizedError):
    msg = "You are not authorized to view or edit the organization"


class TeamNotFound(NotFoundError):
    msg = 'Team not found'


class TeamNameExistsError(ConflictError):
    msg = 'Team name exists'


class TeamOperationError(BadRequestError):
    msg = "Attempt to update a document not yet saved"


# UNAUTHORIZED (translated as 401 in views)
class TeamFailure(UnauthorizedError):
    msg = "You are not authorized to view team entry"


class TeamForbidden(ForbiddenError):
    msg = "You cannot delete Owners team"


class MemberNotFound(NotFoundError):
    msg = 'Member not found'


class MemberConflictError(ConflictError):
    msg = 'Member exists'


class PolicyError(BadRequestError):
    msg = "Policy Rule Error"


# UNAUTHORIZED (translated as 401 in views)
class PolicyUnauthorizedError(ForbiddenError):
    msg = "Policy Unauthorized Error"


# FORBIDDEN (translated as 403 in views)
class BetaForbiddenError(ForbiddenError):
    msg = "Please try a different email"


class VPNTunnelError(ServiceUnavailableError):
    msg = 'VPN Service Error'

class TemplateParseError(BadRequestError):
    msg = "Failed to parse template"
