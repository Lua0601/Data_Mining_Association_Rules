import pandas as pd
import os
import utils 
import numpy as np # Cần numpy cho việc kiểm tra NaN

def load_dataset(path="data/news_dataset.csv"):
    if not os.path.exists(path):
        print(f"⚠️ File not found at {path}.")
        return pd.DataFrame({'content':[]})

    # Đọc file không header, cho phép bỏ qua các dòng lỗi định dạng CSV
    try:
        df = pd.read_csv(path, encoding='utf-8', header=None, engine='python', on_bad_lines='skip', sep=',', quotechar='"') 
    except Exception:
        try:
             df = pd.read_csv(path, encoding='latin1', header=None, engine='python', on_bad_lines='skip', sep=',', quotechar='"')
        except Exception:
            print("❌ Critical error reading CSV file.")
            return pd.DataFrame({'content':[]})

    # 🚨 ĐÃ SỬA: LOGIC TÌM CỘT NỘI DUNG THỰC TẾ
    
    best_column_index = -1
    max_unique_tokens = 0
    
    # Lặp qua các cột (tối đa 20 cột đầu tiên) để tìm cột có nhiều từ khóa nhất
    for i in range(min(df.shape[1], 20)):
        column_data = df.iloc[:, i].fillna('').astype(str).tolist()
        
        # Tạo tokens từ 100 dòng đầu tiên để ước lượng chất lượng cột
        sample_tokens = []
        for text in column_data[:100]:
            sample_tokens.extend(utils.tokenize(text))
        
        unique_tokens = len(set(sample_tokens))
        
        # Chọn cột có số lượng từ khóa duy nhất cao nhất
        if unique_tokens > max_unique_tokens:
            max_unique_tokens = unique_tokens
            best_column_index = i

    if best_column_index != -1 and max_unique_tokens > 50: # Đảm bảo cột không phải cột ID hoặc ngày tháng
        texts = df.iloc[:, best_column_index].fillna('').astype(str).tolist()
        df_result = pd.DataFrame({'content': texts})
        print(f"✅ Found content column at index {best_column_index} with {max_unique_tokens} unique tokens.")
    else:
        print("❌ Could not reliably find content column.")
        return pd.DataFrame({'content':[]})
        
    print(f"✅ Loaded dataset with {len(df_result)} rows (via pandas)")
    return df_result


def to_transactions(df):
    transactions = []
    
    for txt in df['content']:
        if not isinstance(txt, str) or not txt.strip():
            continue
        
        text_for_tokenizing = txt.lower()
        tokens = utils.tokenize(text_for_tokenizing) 
        
        if tokens: 
            transactions.append(list(set(tokens)))
            
    return transactions


def preprocess_save(input_path="data/news_dataset.csv", output_path="data/transactions.csv"):
    df = load_dataset(input_path) 
    transactions = to_transactions(df)
    
    if transactions:
        transaction_strings = [' '.join(t) for t in transactions]
        pd.DataFrame({'transaction': transaction_strings}).to_csv(output_path, index=False, encoding='utf-8-sig')

        #print("📋 Ví dụ 5 giao dịch hợp lệ đầu tiên:")
        #for t in transactions[:5]: 
            #print(t)
        
        # 🚨 ĐÃ SỬA: Lần này số lượng Saved transactions phải lớn hơn 1
        print(f"✅ Saved {len(transactions)} transactions to {output_path}")
    else:
        print("❌ WARNING: No valid transactions were generated.")
        print(f"✅ Saved 0 transactions to {output_path}")
    
    return transactions

if __name__ == '__main__':
    pass