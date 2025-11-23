import re
import pandas as pd
import matplotlib.pyplot as plt
from collections import Counter

# --- CONFIGURATION ---
# Change this to the name of the file you want to analyze (e.g., 'students.txt')
chat_file = 'students.txt' 

def parse_whatsapp_chat(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as file:
            data = file.read()
    except FileNotFoundError:
        print(f"❌ Error: Could not find file '{filepath}'.")
        return None

    # Regex for standard WhatsApp export format
    pattern = r'^(\d{1,2}/\d{1,2}/\d{2,4}), (\d{1,2}:\d{2}[\s\u202f]?[APap][Mm]) - (.*?): (.*)$'
    
    messages = []
    for line in data.split('\n'):
        match = re.match(pattern, line)
        if match:
            date_part, time_part, author, message = match.groups()
            datetime_str = f"{date_part} {time_part}"
            messages.append([datetime_str, author, message])
    
    df = pd.DataFrame(messages, columns=['DateTime', 'Author', 'Message'])
    return df

def analyze_content(df):
    # --- 1. LINK ANALYSIS ---
    all_urls = []
    url_pattern = r'(https?://\S+)' # Finds http or https links
    
    for message in df['Message']:
        found_urls = re.findall(url_pattern, str(message))
        all_urls.extend(found_urls)
        
    print(f"\n🔗 --- TOP 5 LINKS SHARED ---")
    if all_urls:
        for link, count in Counter(all_urls).most_common(5):
            print(f"({count} times) {link}")
    else:
        print("No links found.")

    # --- 2. WORD FREQUENCY ANALYSIS ---
    # Words we want to ignore (Stop Words)
    ignore_words = {'the', 'is', 'to', 'and', 'a', 'in', 'that', 'of', 'for', 'this', 
                    'media', 'omitted', 'message', 'deleted', 'joined', 'using', 
                    'group', 'link', 'added', 'changed', 'security', 'code', 'with'}
    
    all_words = []
    for message in df['Message']:
        # Convert to lowercase and split into words
        words = str(message).lower().split()
        for word in words:
            # Remove punctuation like commas or dots
            clean_word = re.sub(r'[^\w\s]', '', word) 
            if clean_word and clean_word not in ignore_words and len(clean_word) > 3:
                all_words.append(clean_word)
                
    # Create a Chart for Top Words
    top_words = Counter(all_words).most_common(10)
    
    if top_words:
        words, counts = zip(*top_words)
        plt.figure(figsize=(10, 6))
        plt.bar(words, counts, color='salmon', edgecolor='black')
        plt.title('Top 10 Most Used Words', fontsize=16)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig('top_words.png') # Saves a new chart!
        print("\n🗣️ --- TOP WORDS CHART SAVED ---")
        print("Check 'top_words.png' to see what your group talks about most!")

# --- RUN THE ENGINE ---
print("🔄 Analyzing Chat...")
df = parse_whatsapp_chat(chat_file)

if df is not None and not df.empty:
    print(f"✅ Successfully read {len(df)} messages.")
    
    # Run the new analysis functions
    analyze_content(df)
    
    # Run the old "Top Talkers" function too
    print("\n🏆 --- TOP TALKER ---")
    top_talker = df['Author'].value_counts().head(1)
    print(f"The winner is: {top_talker.index[0]} with {top_talker.values[0]} messages!")

else:
    print("❌ No messages found. Check your file name.")