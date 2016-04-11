import operator
from pprint import pformat

from mist.core.user.models import User


# This are autopopulated by the decorators
FILTERS = {}
METRICS = {}
ACTIONS = {}


class Filter(object):
    """Filter is basically a function on a user that returns a bool value.

    This class makes it so that binary operators (&,|,^,~) can be used to
    combine Filter instances. The outcome is always a Filter instance.

    """

    def __init__(self, func):
        """Initiate filter with a callable that takes a user instance as input
        and returns a boolean value. Also registers the function in FILTERS.
        """
        FILTERS[func.func_name] = {'func': self, 'doc': func.__doc__}
        self.func = func

    def __call__(self, user):
        """Filter is mean to be used as a bool function on a user."""
        if not isinstance(user, User):
            raise TypeError("Filter got %r as input of type %s."
                             % (user, type(user)))
        return bool(self.func(user))

    @property
    def func_name(self):
        return self.func.func_name

    def __and__(self, other):
        """Bitwise and "&" operator between filters."""
        if not isinstance(other, Filter):
            raise TypeError("Trying to 'and' filter with %s. %r should be "
                            "instance of Filter." % (type(other), other)
                            % other)
        return Filter(lambda user: self(user) and other(user))

    def __or__(self, other):
        """Bitwise or "|" operator between filters."""
        if not isinstance(other, Filter):
            raise TypeError("Trying to 'or' filter with %s. %r should be "
                            "instance of Filter." % (type(other), other)
                            % other)
        return Filter(lambda user: self(user) or other(user))

    def __xor__(self, other):
        """Bitwise xor "^" operator between filters."""
        if not isinstance(other, Filter):
            raise TypeError("Trying to 'xor' filter with %s. %r should be "
                            "instance of Filter." % (type(other), other)
                            % other)
        return Filter(lambda user: self(user) ^ other(user))

    def __invert__(self):
        """Bitwise not "~" operator on a filter."""
        return Filter(lambda user: not self(user))


class Metric(Filter):
    """Metric is basically a function on a user that returns some value.

    A Metric is a Filter, but it doesn't only return bool. It can be used
    with comparison operators along with some other metric or value. The
    outcome will be a Filter instance.

    """

    def __init__(self, func):
        """Initiate Metric with a callable that takes a user instance as
        input and returns some value. Also register the function in METRICS.
        """
        METRICS[func.func_name] = {'func': self, 'doc': func.__doc__}
        self.func = func

    def __call__(self, user):
        """Metric is meant to be used as a (pure) function on a user."""
        return self.func(user)

    def _cmp(self, other, oper):
        if isinstance(other, Metric):
            return Filter(lambda user: oper(self(user), other(user)))
        if isinstance(other, Filter):
            raise TypeError("Can't compare metric with filter!")
        def f(user):
            metric = self(user)
            value = other
            cast = type(metric)
            if not isinstance(other, cast):
                value = cast(value)
            return oper(metric, value)
        return Filter(f)

    def __lt__(self, other):
        return self._cmp(other, operator.lt)

    def __le__(self, other):
        return self._cmp(other, operator.le)

    def __eq__(self, other):
        return self._cmp(other, operator.eq)

    def __ne__(self, other):
        return self._cmp(other, operator.ne)

    def __gt__(self, other):
        return self._cmp(other, operator.gt)

    def __ge__(self, other):
        return self._cmp(other, operator.ge)


def action(func):
    """Register function in ACTIONS."""
    def wrapped_func(users):
        return func(users)
    ACTIONS[func.func_name] = {'func': func, 'doc': func.__doc__}
    return wrapped_func
