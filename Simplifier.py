letters = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N',\
            'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z', 'a',\
             'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l',\
            'm','n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']
symbols = ['+', '(', ')', "'", '1', '0']


"""
Remove spaces and any label such as F=, check for invalid characters,
then find out how the whole thing came togther for example
For example, in AB+C, the program sees AB and C as two terms joined by +,
and it sees A and B as multiplied together.
"""

def read_expression(user_input):
    user_input = list(user_input)
    my_list = []
    for i in range(len(user_input)):
        if not user_input[i].isspace():
            my_list.append(user_input[i])
    if len(my_list) >= 2 and my_list[0] in letters and my_list[1] == '=':
        my_list = my_list[2:]
    allowed = letters + symbols
    for i in range(len(my_list)):
        char = my_list[i]
        if char not in allowed:
            raise ValueError(f"Unexpected character {char!r}.")
    return parse(my_list)

"""
Split the expression at + signs outside parentheses and count apostrophes.
For example, A'+B(C+D) splits into A' and B(C+D). A has one apostrophe,
and C+D stays together because it is inside parentheses.

And then count the apostrophes (') after a letter or parentheses.
for example A' has one, A'' has two, and (A+B)' has one after the whole group.
Each apostrophe means NOT, so two cancel out and A'' becomes A.
"""

def parse(my_list):
    plus_index = [-1]
    depth = 0
    for index in range(len(my_list)):
        char = my_list[index]
        if char == '(':
            depth += 1
        elif char == ')':
            depth -= 1
            if depth < 0:
                raise ValueError("Closing parenthesis without a matching opening parenthesis.")
        elif char == '+' and depth == 0:
            plus_index.append(index)
    if depth:
        raise ValueError("Missing closing parenthesis.")
    plus_index.append(len(my_list))
    terms = []
    for i in range(len(plus_index) - 1):
        start = plus_index[i]
        end = plus_index[i + 1]
        if start + 1 == end:
            raise ValueError("Enter a term on both sides of + and inside each pair of parentheses.")
        factors = []
        index = start + 1
        while index < end:
            char = my_list[index]
            index += 1
            if char == '(':
                first = index
                depth = 1
                while depth:
                    if my_list[index] == '(':
                        depth += 1
                    elif my_list[index] == ')':
                        depth -= 1
                    index += 1
                base = parse(my_list[first:index - 1])
            elif char in letters or char in ('0', '1'):
                base = char
            else:
                raise ValueError("An apostrophe must follow a letter, constant, or group.")
            count = 0
            while index < end and my_list[index] == "'":
                count += 1
                index += 1
            factors.append((base, count))
        terms.append(tuple(factors))
    return tuple(terms)


ZERO = (('0', 0),)
ONE = (('1', 0),)

"""
The program overall stores A and B' as separate terms.
This function puts them together as "A+B'" so they can be printed.
"""

def expression_text(terms):
    answer = ""
    for i in range(len(terms)):
        if i > 0:
            answer += "+"
        term = terms[i]
        for j in range(len(term)):
            base = term[j][0]
            count = term[j][1]
            if isinstance(base, str):
                answer += base
            else:
                answer += "(" + expression_text(base) + ")"
            answer += "'" * count
    return answer

"""
The function will be used later in the program.
The idea of it is when a Boolean rule says AA becomes A, the program
calls replace() to swap AA for A in the expression.
"""

def replace(items, index, replacement):
    return items[:index] + replacement + items[index + 1:]

"""
The program saves A' as ("A", 1) in the factors list.
"A" is the letter. 1 means it has one apostrophe.

complement() gives you the opposite of what you pass in.
Give it ("A", 0), which means A, and it returns ("A", 1), which means A'.
Give it ("A", 1), which means A', and it returns ("A", 0), which means A.

The idea of this to check whether the opposite is also present.
For example, if it finds both A and A' in AA', it can simplify AA' to 0.
"""

def complement(factor):
    base = factor[0]
    count = factor[1]
    if count % 2 == 0:
        return base, count + 1
    return base, count - 1

"""
The function does not simplify the entire expression. 
Its only job is to find out what is left after removing certain factors.
The rest of your program uses that information to simplify the expression.
This helps the program turn AB+AC into A(B+C).
"""

def subtract_factors(term, factors):
    remaining = list(term)
    for factor in factors:
        if factor not in remaining:
            return None
        remaining.remove(factor)
    return tuple(remaining)

"""
Find the factors that appear in both terms.
For example, AB and AC have A in common.
Return the common factors as a tuple.
This helps the program turn AB+AC into A(B+C).

shared_factors() Finds what is the same.

subtract_factors() Removes what you tell it to remove.
"""

def shared_factors(first, second):
    common = []
    for factor in first:
        if factor in second:
            common.append(factor)
    return tuple(common)

"""
rewrite()
This function will take the Boolean expression as a tuple of terms

For example, if the user enters A+A+0, the data comes in as:
((('A', 0),), (('A', 0),), (('0', 0),))

The function finds the 0 and removes it using the Identity Law,
changing A+A+0 into A+A.

The simplify() function will call the rewrite() again, which changes
A+A into A using the Idempotent Law.

"""

def rewrite(terms):
    if len(terms) > 1:
        if ONE in terms:
            return ONE_SUM, 'Domination Law: X+1=1'
        if ZERO in terms:
            return replace(terms, terms.index(ZERO), ()), 'Identity Law: X+0=X'

    for i in range(len(terms)):
        term = terms[i]
        for j in range(len(term)):
            base = term[j][0]
            count = term[j][1]
            if count >= 2:
                updated = replace(term, j, ((base, count % 2),))
                return replace(terms, i, (updated,)), "Double Complement Law: X''=X"
            if isinstance(base, tuple):
                updated, law = rewrite(base)
                if law:
                    if updated in (ZERO_SUM, ONE_SUM) and j == 0 and not count:
                        factor = updated[0][0]
                    else:
                        factor = (updated, count)
                    return replace(terms, i, (replace(term, j, (factor,)),)), law
                if count:
                    if len(base) == 1:
                        inverted_list = []
                        for factor in base[0]:
                            inverted_list.append((complement(factor),))
                        if len(inverted_list) > 1:
                            law = "De Morgan's Law"
                            replacement = ((tuple(inverted_list), 0),)
                        else:
                            law = "Grouping"
                            replacement = inverted_list[0]
                    else:
                        temp_list = []
                        for part in base:
                            if len(part) == 1:
                                temp_list.append(complement(part[0]))
                            else:
                                temp_list.append(((part,), 1))
                        replacement = tuple(temp_list)
                        law = "De Morgan's Law"
                    return replace(terms, i, (replace(term, j, replacement),)), law
                if base == ZERO_SUM:
                    return replace(terms, i, (ZERO,)), 'Domination Law: X·0=0'
                if base == ONE_SUM:
                    if len(term) == 1:
                        return replace(terms, i, (ONE,)), 'Grouping'
                    updated = replace(term, j, ())
                    return replace(terms, i, (updated,)), 'Identity Law: X·1=X'
                if len(base) == 1:
                    return replace(terms, i, (replace(term, j, base[0]),)), 'Associative Law'
            elif base in ('0', '1') and count:
                if base == '0':
                    value = '1'
                else:
                    value = '0'
                return replace(terms, i, (replace(term, j, ((value, 0),)),)), 'Complement Law'
        if term != ZERO and ZERO[0] in term:
            return replace(terms, i, (ZERO,)), 'Domination Law: X·0=0'
        for j in range(len(term)):
            factor = term[j]
            if complement(factor) in term[j + 1:]:
                return replace(terms, i, (ZERO,)), "Complement Law: XX'=0"
            if factor in term[j + 1:]:
                return replace(terms, i, (replace(term, j, ()),)), 'Idempotent Law: XX=X'
            if factor == ONE[0] and len(term) > 1:
                return replace(terms, i, (replace(term, j, ()),)), 'Identity Law: X·1=X'

    """
    the for "for first in terms"
    checks if one term appears in all the other terms.
    If it does, it takes that common term outside the parentheses.

    For example, if the input is A+AB, it changes it to A(1+B).
    Later, 1+B becomes 1, and A(1) becomes A.

    It does this before applying the Absorption Law so the program
    can show the factoring step first.
    """
    for first in terms:
        if len(terms) < 2:
            break
        remainders = []
        has_other_factors = False
        for part in terms:
            remaining = subtract_factors(part, first)
            if remaining is None:
                break
            if len(remaining) == 0:
                remainders.append(ONE)
            else:
                remainders.append(remaining)
                has_other_factors = True
        if len(remainders) == len(terms) and has_other_factors:
            inner = tuple(remainders)
            group = first + ((inner, 0),)
            return (group,), 'Distributive Law: factor out a common term'
        
    """
    This part compares two terms at a time to see if they can
    be simplified

    For example:
    A+A becomes A (Idempotent Law)
    A+AB becomes A (Absorption Law)
    AB+AB' becomes A(B+B') (Distributive Law)
    A+A' becomes 1 (Complement Law)
    A+A'B becomes A+B (Redundancy Law)

    """

    for i in range(len(terms)):
        first = terms[i]
        for j in range(i + 1, len(terms)):
            second = terms[j]
            if set(first) == set(second):
                return replace(terms, j, ()), 'Idempotent Law: X+X=X'
            if set(first) < set(second):
                return replace(terms, j, ()), 'Absorption Law: X+XY=X'
            if set(second) < set(first):
                return replace(terms, i, ()), 'Absorption Law: X+XY=X'
            shared = shared_factors(first, second)
            left = subtract_factors(first, shared)
            right = subtract_factors(second, shared)
            for single, other in ((left, right), (right, left)):
                if len(single) != 1 or complement(single[0]) not in other:
                    continue
                if shared:
                    group = shared + (((left, right), 0),)
                    updated = replace(replace(terms, j, ()), i, (group,))
                    return updated, 'Distributive Law: factor out common factors'
                remaining = subtract_factors(other, (complement(single[0]),))
                updated_terms = replace(terms, j, ())
                if len(remaining) == 0:
                    updated_terms = replace(updated_terms, i, (ONE,))
                    return updated_terms, "Complement Law: X+X'=1"
                updated_terms = replace(updated_terms, i, (single, remaining))
                return updated_terms, "Redundancy Law: X+X'Y=X+Y"

    """
    This part looks for expressions inside parentheses that can
    be expanded using the Distributive Law.

    For example, A(B+C) becomes AB+AC.

    """

    for i in range(len(terms)):
        term = terms[i]
        for j in range(len(term)):
            base = term[j][0]
            count = term[j][1]
            if isinstance(base, tuple) and not count:
                expanded = []
                order_changed = False
                for part in base:
                    new_term = replace(term, j, part)
                    only_letters = True
                    for factor in new_term:
                        if not isinstance(factor[0], str):
                            only_letters = False
                            break
                    if only_letters:
                        ordered = tuple(sorted(new_term))
                        if ordered != new_term:
                            order_changed = True
                        new_term = ordered
                    expanded.append(new_term)
                law = 'Distributive Law: X(Y+Z)=XY+XZ'
                if order_changed:
                    law += ' + Commutative Law: XY=YX'
                return replace(terms, i, tuple(expanded)), law
    return terms, None


ZERO_SUM = (ZERO,)
ONE_SUM = (ONE,)


# product_text() converts a product into readable text, such as AB.

def product_text(product):
    if len(product) == 0:
        return '1'
    term = tuple(sorted(product))
    return expression_text((term,))


# sum_text() combines all products into one expression, such as AB+AC.
def sum_text(products):
    if len(products) == 0:
        return '0'
    terms = []
    for product in products:
        terms.append(product_text(product))
    terms.sort()
    return '+'.join(terms)

# fits_region() checks if a product can match a region without opposite factors.

def fits_region(product, region):
    for factor in product:
        if complement(factor) in region:
            return False
    return True

# uncovered() finds a case that is not covered by the selected products, if one exists.

def uncovered(region, cover):
    compatible = []
    for product in cover:
        if product <= region:
            return None
        if fits_region(product, region):
            compatible.append(product)
    if not compatible:
        return region
    factor = min(compatible[0] - region)
    for literal in (factor, complement(factor)):
        point = uncovered(region | {literal}, compatible)
        if point is not None:
            return point
    return None

"""
cover_score() counts how many terms and letters an expression has.
It helps the program to compare expressions by choosing one with
the fewest terms first, then the fewest letters.
For example, AB+AC has 2 terms and 4 letters.
"""
def cover_score(cover):
    letter_count = 0
    for product in cover:
        letter_count += len(product)
    return len(cover), letter_count, sum_text(cover)

"""
This function checks which terms we actually need in the the expression.
It tries different groups of terms and keeps the shortest
"""
def minimum_cover(products):
    ordered = sorted(products, key=product_text)
    variables = set()
    for product in products:
        for factor in product:
            variables.add(factor[0])
    best = products
    visited = set()
    required = set()
    for product in ordered:
        other_products = []
        for other in ordered:
            if other != product:
                other_products.append(other)
        if uncovered(product, other_products) is not None:
            required.add(product)

    covers_to_check = [frozenset(required)]
    while covers_to_check:
        chosen = covers_to_check.pop()
        if chosen in visited or len(chosen) > len(best):
            continue
        visited.add(chosen)
        cover = []
        for product in ordered:
            if product in chosen:
                cover.append(product)
        point = None
        for region in ordered:
            point = uncovered(region, cover)
            if point is not None:
                break
        if point is None:
            if cover_score(chosen) < cover_score(best):
                best = chosen
            continue
        if len(chosen) == len(best):
            continue
        assigned = set()
        for factor in point:
            assigned.add(factor[0])
        full_point = set(point)
        for letter in variables:
            if letter not in assigned:
                full_point.add((letter, 0))
        for i in range(len(ordered) - 1, -1, -1):
            product = ordered[i]
            if product <= full_point:
                next_cover = set(chosen)
                next_cover.add(product)
                covers_to_check.append(frozenset(next_cover))
    return best

"""
This function is to print the result one 
simplified experssion at a time 
and the name of the law used to make that change.
"""
def show(expression, law):
    print(f"= {expression}")
    print(law)
    print()

"""
This function tries to simplify the expression even more
after rewrite() is finished.

It uses the Consensus Law to add helpful terms and the
Absorption Law to remove unnecessary terms.

"""
def minimize(products):
    while True:
        ordered = sorted(products, key=product_text)
        added = None
        for i in range(len(ordered)):
            first = ordered[i]
            for j in range(i + 1, len(ordered)):
                second = ordered[j]
                opposite = []
                for factor in first:
                    if complement(factor) in second:
                        opposite.append(factor)
                if len(opposite) != 1:
                    continue
                factor = opposite[0]
                candidate = (first | second) - {factor, complement(factor)}
                already_covered = False
                for product in products:
                    if product <= candidate:
                        already_covered = True
                        break
                if not already_covered:
                    added = candidate
                    break
            if added is not None:
                break
        if added is None:
            break
        products = products | {added}
        show(sum_text(products), "Consensus Law: XY+X'Z=XY+X'Z+YZ")
        for term in sorted(products, key=product_text):
            if added < term:
                products = products - {term}
                show(sum_text(products), 'Absorption Law: X+XY=X')

    best = minimum_cover(products)
    for term in sorted(products - best, key=product_text):
        cover = sorted(best, key=product_text)
        pieces = set()

        pieces_to_check = [term]
        while pieces_to_check:
            piece = pieces_to_check.pop()
            already_covered = False
            candidate = None
            for product in cover:
                if product <= piece:
                    already_covered = True
                    break
                if candidate is None and fits_region(product, piece):
                    candidate = product
            if already_covered:
                pieces.add(piece)
            else:
                factor = min(candidate - piece)
                pieces_to_check.append(piece | {complement(factor)})
                pieces_to_check.append(piece | {factor})

        rest = products - {term}
        expanded = rest | pieces
        show(sum_text(expanded), "Complement and Distributive Laws: X=X(Y+Y')=XY+XY'")
        for piece in sorted(pieces - rest, key=product_text):
            expanded -= {piece}
            show(sum_text(expanded), 'Absorption Law: X+XY=X')
        products = rest
    return best

"""
This function manages the simplification process.
It calls rewrite() to simplify the expression step by step
and uses show() to display each change and the law used.

"""

def simplify(terms):
    print(expression_text(terms))
    print()
    while True:
        updated, law = rewrite(terms)
        if law is None:
            break
        show(expression_text(updated), law)
        terms = updated
    if terms in (ZERO_SUM, ONE_SUM):
        return expression_text(terms)
    products = set()
    for term in terms:
        products.add(frozenset(term))
    best = minimize(products)
    if best == products:
        return expression_text(terms)
    return sum_text(best)


def main():
    print("Use + for OR, write variables next to each other for AND (AB), and use ' for NOT (A').")
    prompt = "Enter a Boolean expression (e.g. F=AB(CA'+A)+B') or type cancel to exit: "
    while True:
        try:
            user_input = input(prompt)
            if user_input.strip().lower() in ('cancel', 'quit'):
                break
            terms = read_expression(user_input)
            result = simplify(terms)
            print(f"Final result: {result}")
            print()
            prompt = "Enter another Boolean expression or type cancel to exit: "
        except ValueError as error:
            print(f"Input error: {error}")
        except RecursionError:
            print("This expression exceeds Python's recursion limit.")
        except (EOFError, KeyboardInterrupt):
            print()
            break

main()
