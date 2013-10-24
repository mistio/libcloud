import logging
import argparse
from pymongo import MongoClient
from filters_actions import FILTERS, METRICS, ACTIONS
from complexpr import TreeNode, ExprParser
import operator as Op

logging.basicConfig(level=logging.WARNING)
log = logging.getLogger()

def comparison(metric, op, value):
    def f(user):
        m = metric(user)
        v = type(m)(value)
        return op(m, v)
    return f

OPS = {
    'or': lambda filt1, filt2: lambda x: filt1(x) or filt2(x),
    'xor': lambda filt1, filt2: lambda x: filt1(x) ^ filt2(x),
    'and': lambda filt1, filt2: lambda x: filt1(x) and filt2(x),
    'not': lambda filt1: lambda x: not filt1(x),
    'eq': lambda metric, value: comparison(metric, Op.eq, value),
    'ne': lambda metric, value: comparison(metric, Op.ne, value),
    'gt': lambda metric, value: comparison(metric, Op.gt, value),
    'ge': lambda metric, value: comparison(metric, Op.ge, value),
    'lt': lambda metric, value: comparison(metric, Op.lt, value),
    'le': lambda metric, value: comparison(metric, Op.le, value),
}

parser = ExprParser()
parser.add_op('or', num_op=2, pri=40)
parser.add_op('xor', num_op=2, pri=30)
parser.add_op('and', num_op=2, pri=20)
parser.add_op('not', num_op=1, pri=10)
parser.add_op('eq', num_op=2, pri=5)
parser.add_op('ne', num_op=2, pri=5)
parser.add_op('gt', num_op=2, pri=5)
parser.add_op('ge', num_op=2, pri=5)
parser.add_op('lt', num_op=2, pri=5)
parser.add_op('le', num_op=2, pri=5)

ap = argparse.ArgumentParser(description="Filter users and perform actions on them.")
ap.add_argument('-f',
                '--filter',
                metavar='exp',
                help="Filter expression. Can use 'and', 'or', 'not', \
                    'xor' for complex queries. If missing it will be \
                    asked interactively. Available filters = %s."
                    % FILTERS.keys()
                )
ap.add_argument('-o',
                '--operation',
                metavar='op',
                default='print_users',
                help="Operation to perform. Available operations = %s. \
                    If filter not specified, operation will be asked \
                    interactively. If filter specified and operation \
                    isn't then it just displays the users."
                    % ACTIONS.keys()
                )
ap.add_argument('-m',
                '--mongo-uri',
                metavar='uri',
                default='localhost:27017',
                help="Mongo uri (default='localhost:27017')"
                )


def get_filter_func(parser, expression):
    try:
        tree = parser.parse(expression)
    except Exception as e:
        print "Grammatic error: '%s'." % e
    else:
        print tree
        try:
            f = _compose_filter(tree)
        except Exception as e:
            print "Syntactic error: '%s'." % e
        else:
            return f
    return None


def _compose_filter(tree):
    if tree.operands:
        if tree.value in OPS:
            op = OPS[tree.value]
            child_funcs = []
            for child in tree.operands:
                child_funcs.append(_compose_filter(child))
            return op(*child_funcs)
        else:
            raise Exception("Operator '%s' not recognised." % tree.value)
    else:
        if tree.value in FILTERS:
            return FILTERS[tree.value]
        elif tree.value in METRICS:
            return METRICS[tree.value]
        else:
            return tree.value

def shell(users, mongo_uri):
    filter_help = """
Filter users.
Available filters: %s .
You can use logical gates like 'and', 'or', 'not', 'xor' to use 
multiple filters. 
  Ex: '(has_mon or has_customerId) and not is_admin'.
""" % FILTERS.keys()
    action_help = """
Act on selected users. 
Available actions: %s.
Enter 'exit' or 'quit' to terminate.
""" % ACTIONS.keys()
    while True:
        print "="*5, "User Actions Shell", "="*5
        print filter_help
        text = raw_input("Insert expression: ")
        f = get_filter_func(parser, text)
        if f:
            break
        print "Try again."
        
    users = filter(f, users)
    ACTIONS['print_users'](users)
    
    while True:
        print action_help
        text = raw_input("Select action: ")
        if text in ['exit', 'quit']:
            return
        if text in ACTIONS:
            ACTIONS[text](users, mongo_uri)
        else:
            print "Unrecognised action. Try again."
    
def main(mongo_uri, expr, action=None):    
    # Initialize mongo connection
    print "Connecting to mongo '%s'" % mongo_uri
    conn = MongoClient(mongo_uri)
    if not conn:
        log.error("Can't connect to mongodb.")
        raise Exception("Can't connect to mongodb.")
    db = conn['mist']
    users = db.users.find()
    
    log.debug("Parser: %s" % parser)
    
    if not expr:
        shell(users, mongo_uri)
    else:
        f = get_filter_func(parser, expr)
        if not f:
            raise Exception("Bad filter expression: '%s'" % expr)
        users = filter(f, users)
        print "Number of filtered users: %d." % len(users)
        if action:
            if action in ACTIONS:
                return ACTIONS[action](users, mongo_uri)
            else:
                raise Exception("Action '%s' not recognised" % action)
        else:
            return users

if __name__ == "__main__":
    args = ap.parse_args()
    main(args.mongo_uri, args.filter, args.operation)
