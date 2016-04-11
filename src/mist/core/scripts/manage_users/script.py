import logging
import argparse
import operator
import collections
from time import sleep
from pprint import pformat

from pymongo import MongoClient

from mist.core import config
from mist.core.user.methods import get_all_users
from mist.core.scripts.manage_users.complexpr import ExprParser
from mist.core.scripts.manage_users.base import FILTERS, METRICS, ACTIONS
from mist.core.scripts.manage_users.base import Filter


logging.basicConfig(level=logging.WARNING)
log = logging.getLogger()


OPS = {
    'or': {'num_op': 2, 'pri': 40, 'op': operator.or_},
    'xor': {'num_op': 2, 'pri': 30, 'op': operator.xor},
    'and': {'num_op': 2, 'pri': 20, 'op': operator.and_},
    'not': {'num_op': 1, 'pri': 10, 'op': operator.inv},
    'eq': {'num_op': 2, 'pri': 5, 'op': operator.eq},
    'ne': {'num_op': 2, 'pri': 5, 'op': operator.ne},
    'gt': {'num_op': 2, 'pri': 5, 'op': operator.gt},
    'ge': {'num_op': 2, 'pri': 5, 'op': operator.ge},
    'lt': {'num_op': 2, 'pri': 5, 'op': operator.lt},
    'le': {'num_op': 2, 'pri': 5, 'op': operator.le}
}


EXPR_PARSER = ExprParser()
for op in OPS:
    EXPR_PARSER.add_op(op, num_op=OPS[op]['num_op'], pri=OPS[op]['pri'])


FILTERS_HELP = """Filters are functions on a user that return bool values.
Filters can be combined using logical operations 'and', 'or', 'xor', 'not' and
parenthesis. Available filters are:
%s
""" % pformat({name: FILTERS[name]['doc'] for name in FILTERS})


METRICS_HELP = """Metrics are functions on a user that return a value.
They can be used as filters in which case their returned valued is booled.
Everything that applies to filters also applies to metrics. However, metrics
can also be combined with other metrics or values using some comparison
operator (lt, le, eq, ne, gt, ge). The outcome of the comparison is always a
filter. Available metrics are:
%s
""" % pformat({name: METRICS[name]['doc'] for name in METRICS})


ACTIONS_HELP = """Actions are functions on a collection of users.
Available actions are:
%s
""" % pformat({name: ACTIONS[name]['doc'] for name in ACTIONS})


def compose_filter(expression):
    """Parse filter expression and return filter function."""
    def _compose_filter(tree):
        """Recursively combine filters."""
        if tree.operands:
            if tree.value in OPS:
                op = OPS[tree.value]['op']
                children = [_compose_filter(child) for child in tree.operands]
                return op(*children)
            else:
                raise Exception("Operator '%s' not recognised." % tree.value)
        else:
            if tree.value in FILTERS:
                return FILTERS[tree.value]['func']
            elif tree.value in METRICS:
                return METRICS[tree.value]['func']
            else:
                return tree.value

    try:
        tree = EXPR_PARSER.parse(expression)
    except Exception as exc:
        print "Grammatic error: %r." % exc
    else:
        print tree
        print
        try:
            filter_func = _compose_filter(tree)
            if isinstance(filter_func, Filter):
                return filter_func
        except Exception as exc:
            print "Syntactic error: %r." % exc
    return None


def shell(mongo_uri=config.MONGO_URI):
    users = get_all_users(mongo_uri)
    while True:
        print "=" * 5, "User Actions Shell", "=" * 5
        print "\n%s\n%s" % (FILTERS_HELP, METRICS_HELP)
        expression = raw_input("Insert expression: ")
        filter_func = compose_filter(expression)
        if filter_func:
            break
        print "ERROR: Invalid filter expression. Try again.\n"

    users = filter(filter_func, users)
    print "%d users found!\n" % len(users)

    while True:
        print ACTIONS_HELP
        action = raw_input("Select action: ")
        print
        if action in ['exit', 'quit']:
            return
        if action in ACTIONS:
            ACTIONS[action]['func'](users)
        else:
            print "Error: Invalid action. Try again."


def run(expression, action=None, mongo_uri=config.MONGO_URI):
    users = get_all_users(mongo_uri)
    filter_func = compose_filter(expression)
    if not filter_func:
        raise Exception("Invalid filter expression: '%s'." % expression)
    users = filter(filter_func, users)
    print "Number of filtered users: %d." % len(users)
    if action:
        if action in ACTIONS:
            return ACTIONS[action]['func'](users)
        else:
            raise Exception("Invalid action '%s'." % action)
    else:
        return users


def main():
    argparser = argparse.ArgumentParser(
        description="Filter users and perform actions on them."
    )
    argparser.add_argument(
        '-f',
        '--filter',
        metavar='exp',
        dest='expression',
        help=("Filter expression. Can use 'and', 'or', 'not', 'xor' for "
              "complex queries. If missing it will be asked interactively."
              "\n%s\n%s" %(FILTERS_HELP, METRICS_HELP))
    )
    argparser.add_argument(
        '-o',
        '--operation',
        metavar='op',
        default='print_users',
        help=("Operation to perform. If filter not specified, operation will "
        "be asked interactively. If filter specified and operation isn't, "
        "then it just displays the users.\n%s" % ACTIONS_HELP)
    )
    argparser.add_argument(
        '-m',
        '--mongo-uri',
        metavar='uri',
        default=config.MONGO_URI,
        help="Mongo uri (default='%s')" % config.MONGO_URI
    )
    args = argparser.parse_args()
    expression = args.expression
    action = args.operation
    mongo_uri = args.mongo_uri or config.MONGO_URI

    if not expression:
        shell(mongo_uri)
    else:
        run(expression, action, mongo_uri)

if __name__ == "__main__":
    main()
