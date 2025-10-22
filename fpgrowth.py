from collections import defaultdict, namedtuple
import utils 
import sys
import itertools 

# Khai báo các class và hàm phụ trước
class FPTreeNode:
    def __init__(self, item, count, parent):
        self.item = item
        self.count = count
        self.parent = parent
        self.children = {}
        self.link = None

    def increment(self, n=1):
        self.count += n

def build_fp_tree(transactions, min_support):
    # first pass: count item frequency
    freq = defaultdict(int)
    for trans in transactions:
        for item in trans:
            freq[item] += 1
    # remove infrequent
    N = len(transactions)
    freq = {k:v for k,v in freq.items() if v / N >= min_support}
    if not freq:
        return None, None
    # order items by frequency desc for each transaction
    header = {k: [v, None] for k,v in sorted(freq.items(), key=lambda x: (-x[1], x[0]))}
    root = FPTreeNode(None, 1, None)
    for trans in transactions:
        ordered = [item for item in sorted(trans, key=lambda x: (-freq.get(x,0), x)) if item in freq]
        current = root
        for item in ordered:
            if item in current.children:
                current.children[item].increment(1)
            else:
                newnode = FPTreeNode(item, 1, current)
                current.children[item] = newnode
                # update header link
                if header[item][1] is None:
                    header[item][1] = newnode
                else:
                    node = header[item][1]
                    while node.link is not None:
                        node = node.link
                    node.link = newnode
            current = current.children[item]
    return root, header

def ascend_tree(node):
    path = []
    while node and node.parent and node.parent.item is not None:
        node = node.parent
        path.append(node.item)
    return path

def find_prefix_paths(base_pat, header):
    paths = []
    node = header[base_pat][1]
    while node is not None:
        path = ascend_tree(node)
        if path:
            paths.append((path, node.count))
        node = node.link
    return paths

def mine_tree(header, min_support, prefix, freq_itemsets, N):
    # header: dict item -> [count, node]
    items = sorted(header.items(), key=lambda x: (x[1][0], x[0]))
    for base_pat, (count, node) in items:
        support = count / N
        new_freq_set = prefix.copy()
        new_freq_set.add(base_pat)
        freq_itemsets[tuple(sorted(new_freq_set))] = support
        # build conditional pattern base
        conditional_patterns = find_prefix_paths(base_pat, header)
        # build conditional transactions
        cond_trans = []
        for path, cnt in conditional_patterns:
            # replicate path by count
            for i in range(cnt):
                cond_trans.append(path)
        # build conditional tree
        cond_root, cond_header = build_fp_tree(cond_trans, min_support) if cond_trans else (None, None)
        if cond_header and cond_root:
            mine_tree(cond_header, min_support, new_freq_set, freq_itemsets, N)

def get_frequent_itemsets_fp(transactions, min_support=0.05):
    N = len(transactions)
    root, header = build_fp_tree(transactions, min_support)
    if not header:
        return {}
    # set header counts appropriately
    for k in header.keys():
        # compute count sum via linked nodes
        s = 0
        node = header[k][1]
        while node:
            s += node.count
            node = node.link
        header[k][0] = s
    freq_itemsets = {}
    mine_tree(header, min_support, set(), freq_itemsets, N)
    return freq_itemsets

def generate_rules_from_freq(freq_itemsets, transactions, min_confidence):
    # similar to apriori generate_rules
    support = freq_itemsets
    rules = []
    N = len(transactions)
    for itemset in list(support.keys()):
        if len(itemset) < 2:
            continue
        itemset_set = set(itemset)
        subsets = []
        for i in range(1, len(itemset)):
            for comb in itertools.combinations(itemset, i):
                subsets.append(set(comb))
        for A in subsets:
            B = itemset_set - A
            A_t = tuple(sorted(A))
            B_t = tuple(sorted(B))
            sup_itemset = support.get(tuple(sorted(itemset)), 0)
            sup_A = support.get(tuple(sorted(A_t)), 0)
            if sup_A == 0:
                continue
            confidence = sup_itemset / sup_A
            if confidence >= min_confidence:
                sup_B = support.get(tuple(sorted(B_t)), 0)
                lift = confidence / sup_B if sup_B>0 else 0
                rules.append({
                    'antecedents': list(sorted(A_t)),
                    'consequents': list(sorted(B_t)),
                    'support': round(sup_itemset, 4),
                    'confidence': round(confidence, 4),
                    'lift': round(lift, 4)
                })
    return rules

def run_fpgrowth(transactions, min_support=0.05, min_confidence=0.7, output_path='results/results_fpgrowth.csv'):
    # Hàm điều phối chính
    freq_itemsets = get_frequent_itemsets_fp(transactions, min_support)
    rules = generate_rules_from_freq(freq_itemsets, transactions, min_confidence)
    utils.save_rules(rules, output_path)
    print(f"FP-Growth: found {len(rules)} rules. Saved to {output_path}")
    return rules

if __name__ == '__main__':
    import preprocessing
    trans = preprocessing.preprocess_save()
    run_fpgrowth(trans, min_support=0.05, min_confidence=0.7)