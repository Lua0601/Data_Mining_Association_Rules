import re
import pandas as pd

def clean_text(text):
    """
    Xử lý text tiếng Việt (tối ưu hóa làm sạch)
    """
    if not isinstance(text, str):
        text = str(text)
    text = text.lower()
    
    # Loại bỏ TẤT CẢ ký tự không phải chữ cái Tiếng Việt/Latinh/khoảng trắng
    text = re.sub(r'[^a-zA-ZÀ-ỹĂăÂâÊêÔôƠơƯưĐđ\s]', ' ', text)
    
    # Chuẩn hóa khoảng trắng
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def tokenize(text):
    """
    Tách text thành danh sách từ (tokens) - BỎ qua giới hạn độ dài để khắc phục lỗi logic 3449->1
    """
    txt = clean_text(text)
    
    # 🚨 ĐÃ SỬA LỖI GỐC: Chỉ cần split và giữ lại các từ không rỗng.
    tokens = [t for t in txt.split() if len(t.strip()) > 0] 
    return tokens


def save_rules(rules, output_path):
    # Dùng cách ghi file chuẩn của utils
    if not rules:
        df = pd.DataFrame(columns=['antecedents','consequents','support','confidence','lift'])
    else:
        df = pd.DataFrame(rules)
    df.to_csv(output_path, index=False, encoding='utf-8-sig')