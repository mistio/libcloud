import logging

log = logging.getLogger('ExprParser')

class TreeNode():
    value = ''
    operands = []
    
    def __init__(self, value, operands):
        self.value = value
        self.operands = operands
    
    def __str__(self, depth=0):
        if not depth:
            ret = "Printing expression as a tree:"
        else:
            ret = ""
        # Print 1st operand
        if self.operands:
            ret += self.operands[0].__str__(depth + 1)
        # Print own value
        ret += "\n" + ("    "*depth) + str(self.value)
        # Print 2nd operand
        if self.operands and len(self.operands) == 2:
            ret += self.operands[1].__str__(depth + 1)
            
        return ret


class Operator():
    name = ''   # name like '*' or 'and' etc
    num_op = 0  # number of operands for this operator
    pri = 0     # priority rank, positive int, eg pri(*)<pri(+)
    desc = ''   # description, optional

    def __init__(self, name, num_op, pri, desc=''):
        self.name, self.desc = name, desc
        self.num_op, self.pri = num_op, pri

    def __str__(self):
        return "'%s'(%dx,%dpr)" % (self.name, self.num_op, self.pri)


class ExprParser():
    ops = []

    def add_op(self, name, num_op, pri, desc=''):
        """"Add an operator to the parser.
        name: ex '*' or 'and' or '&' or '^'
        num_op: number of operands. ex 2 for '+', one for logical 'not'
        pri: priority rank, positive int, ex pri(*)<pri(+)
        desc: description, optional
        """

        self.ops.append(Operator(name, num_op, pri, desc))

    def parse(self, text):
        """Parses text and returns a TreeNode instance
        """
        
        log.debug("text: '%s'" % text)
        words = self._preparse_text(text)
        log.debug("words = %s" % words)
        nest_words = self._nest(words)
        log.debug("nested words = %s" % nest_words)
        tree = self._make_tree(nest_words)
        return tree

    def _preparse_text(self, text):
        # insert whitespace around groups for easier splitting
        for c in ['(', ')']:
            text = (" %s " % c).join(text.split(c))
        words = text.split()
        return words

    def _nest(self, words):
        nest_words = []
        i = 0
        while i < len(words):
            word = words[i]
            if word is '(':
                log.debug("Found opening bracket.")
                i_old = i
                depth = 1
                while i < len(words)-1 and depth:
                    i += 1
                    word = words[i]
                    if word is '(':
                        depth += 1
                    elif word is ')':
                        depth -= 1
                if depth:
                    raise Exception("Missing ')'")
                nest_words.append(self._nest(words[i_old+1:i]))
            elif word is ')':
                raise Exception("Found ')' without corresponding '('")
            else:
                nest_words.append(word)
            i += 1
        return nest_words
        
    def _make_tree(self, nest_words):
        ops = self.ops
        get_names = lambda ops: [op.name for op in ops]
        # get rid off multiple nesting due to redundant grouping
        while len(nest_words) == 1 and type(nest_words) == list:
            nest_words = nest_words.pop()
            
        # check if in a tree leaf (variable, not operator)
        if type(nest_words) == str:
            word = nest_words
            if word in get_names(ops):
                raise Exception("Found operator without operands.")
            else:
                return TreeNode(value=word, operands=[])

        pris = sorted([op.pri for op in ops], reverse=True)
        get_ops_w_pri = lambda pri: filter(lambda op: op.pri == pri, ops)
        get_op_w_name = lambda name: filter(lambda op: op.name == name, ops)[0]
        
        for pri in pris:
            ops_w_pri = get_ops_w_pri(pri)
            log.debug("ops_w_pri = %s" % ','.join([str(op) for op in ops_w_pri]))
            i = 0
            while i < len(nest_words):
                word = nest_words[i]
                log.debug("word = '%s'" % word) 
                if type(word) == str and word in get_names(ops_w_pri):
                    op = filter(lambda op: op.name == word, ops)[0]
                    operands = []
                    if op.num_op == 2:
                        if i == 0 or i == len(nest_words)-1:
                            raise Exception("Found an operator that should have 2 operands with only one.")
                        left = self._make_tree(nest_words[:i])
                        operands.append(left)
                    elif op.num_op == 1:
                        if i != 0 or i == len(nest_words)-1:
                            raise Exception("Found an operator that should have 1 operand. Either it misses the operand or it is on the wrong side.")
                    right = self._make_tree(nest_words[i+1:])
                    operands.append(right)
                    return TreeNode(value=op.name, operands=operands)
                i += 1
                    
    def __str__(self):
        ret = "operands: "
        for op in self.ops:
            ret += str(op) + ','
        return ret[:-1]


if __name__ == '__main__':
    while True:
        print "="*5, "Expression Parser", "="*5
        text = raw_input("Insert expression: ")
        parser = ExprParser()
        parser.add_op('or', num_op=2, pri=40)
        parser.add_op('xor', num_op=2, pri=30)
        parser.add_op('and', num_op=2, pri=20)
        parser.add_op('not', num_op=1, pri=10)
        log.debug("Parser: %s" % parser)
        try:
            tree = parser.parse(text)
        except Exception as e:
            print "An exception occured: '%s'. Try again." % e
        else:
            break
    print tree
