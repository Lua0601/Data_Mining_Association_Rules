import itertools
from collections import defaultdict
import utils # Đã sửa

def get_frequent_itemsets(transactions, min_support):
    # transactions: list of lists
    N = len(transactions)
    item_counts = defaultdict(int)
    for trans in transactions:
        for item in trans:
            item_counts[(item,)] += 1
    # frequent 1-itemsets
    L = []
    freq_itemsets = {}
    L1 = {tuple([k[0]]): v for k,v in item_counts.items() if v / N >= min_support}
    L.append(L1)
    k = 2
    while True:
        prev_L = list(L[-1].keys())
        candidates = set()
        # join step: combine previous frequent itemsets
        for a in prev_L:
            for b in prev_L:
                union = tuple(sorted(set(a).union(set(b))))
                if len(union) == k:
                    candidates.add(union)
        # count candidates
        cand_count = defaultdict(int)
        for trans in transactions:
            s = set(trans)
            for cand in candidates:
                if set(cand).issubset(s):
                    cand_count[cand] += 1
        Lk = {cand:cnt for cand,cnt in cand_count.items() if cnt / N >= min_support}
        if not Lk:
            break
        L.append(Lk)
        k += 1
    # flatten into single dict with support
    all_freq = {}
    for level in L:
        for itemset, cnt in level.items():
            all_freq[itemset] = cnt / N
    return all_freq

def generate_rules(freq_itemsets, transactions, min_confidence):
    N = len(transactions)
    # support lookup
    support = freq_itemsets  # itemset(tuple) -> support
    rules = []
    for itemset in list(support.keys()):
        if len(itemset) < 2:
            continue
        itemset_set = set(itemset)
        # generate all non-empty proper subsets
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

def run_apriori(transactions, min_support=0.02, min_confidence=0.6, output_path='results/results_apriori.csv'):
    # Đã đặt đúng thứ tự hàm nên không còn lỗi NameError
    freq_itemsets = get_frequent_itemsets(transactions, min_support)
    rules = generate_rules(freq_itemsets, transactions, min_confidence)
    utils.save_rules(rules, output_path)
    print(f"Apriori: found {len(rules)} rules. Saved to {output_path}")
    return rules

if __name__ == '__main__':
    import preprocessing
    trans = preprocessing.preprocess_save()
    run_apriori(trans, min_support=0.2, min_confidence=0.6)