import os
import json
import sys
from urllib.parse import urlparse
from urllib.request import url2pathname

def load_language_config(script_name):
    script_name = script_name.strip().lower()
    raw_path = __file__
    
    if raw_path.startswith("file:"):
        parsed_url = urlparse(raw_path)
        base_dir = os.path.dirname(url2pathname(parsed_url.path))
    else:
        base_dir = os.path.dirname(os.path.abspath(raw_path))
        
    lang_file_path = os.path.join(base_dir, "niw_languages", f"{script_name}.json")
    
    if not os.path.exists(lang_file_path):
        raise FileNotFoundError(f"⚠️ Language file not found. Expected path: {lang_file_path}")
        
    with open(lang_file_path, "r", encoding="utf-8") as f:
        return json.load(f)

def get_sub100_phrase(num, lang_config, script_name):
    if num == 0:
        return ""
    if num < 10:
        # Special case: 'eins' becomes 'ein' when combined inside larger phrases (like einhundert)
        if num == 1 and script_name == "german":
            return "ein"
        return lang_config["digits"][num]
        
    num_str = str(num)
    if num_str in lang_config["compounds"]:
        return lang_config["compounds"][num_str]
        
    tens = str((num // 10) * 10)
    ones = num % 10
    ones_word = lang_config["digits"][ones]
    tens_word = lang_config["compounds"][tens]
    
    if script_name == "german":
        # GERMAN REVERSAL: ones + "und" + tens as a single merged string
        # e.g., 25 -> fünf + und + zwanzig = fünfundzwanzig
        # 'eins' becomes 'ein' here too (e.g., einundzwanzig)
        if ones == 1:
            ones_word = "ein"
        return f"{ones_word}und{tens_word}"
        
    if script_name == "arabic":
        return f"{ones_word} و{tens_word}" if ones > 0 else tens_word
        
    if script_name in ["english", "english-india", "english-us", "english-uk"]:
        return f"{tens_word}-{ones_word}" if ones > 0 else tens_word
        
    return ""
def convert_japanese_block(num, lang_config, script_name):
    """Specialized internal processor to handle Japanese 4-digit sub-blocks (under 10,000)."""
    if num == 0:
        return ""
        
    parts = []
    thousands = num // 1000
    remainder = num % 1000
    
    if thousands > 0:
        # In Japanese, "1000" is just "Sen", but "3000" is "San-Juu-Sen" / "San-Sen"
        prefix = lang_config["digits"][thousands] if thousands > 1 else ""
        parts.append(f"{prefix}{lang_config['qualifiers']['3']}".strip())
        
    hundreds = remainder // 100
    remainder = remainder % 100
    
    if hundreds > 0:
        prefix = lang_config["digits"][hundreds] if hundreds > 1 else ""
        parts.append(f"{prefix}{lang_config['qualifiers']['2']}".strip())
        
    if remainder > 0:
        parts.append(get_sub100_phrase(remainder, lang_config, script_name))
        
    return " ".join(parts)

def convert_number_to_words(number_str, script_name):
    script_name = script_name.strip().lower()

    try:
        lang_config = load_language_config(script_name)
        err_invalid = lang_config["errors"]["invalid_integer"]
        err_limit = lang_config["errors"]["exceeds_limit"]
    except FileNotFoundError as e:
        return str(e)
    except json.JSONDecodeError:
        return f"❌ System Error: The language file '{script_name}.json' contains formatting or syntax errors."
    except KeyError as e:
        return f"❌ Configuration Error: Missing mandatory layout structure field block: {str(e)}"
    except Exception as e:
        return f"💥 Unexpected System Error: {str(e)}"

    if isinstance(number_str, float):
        number_str = str(int(number_str))
    else:
        number_str = str(number_str).strip()

    if not number_str.isdigit():
        return err_invalid
        
    number_str = str(int(number_str))  
    num_len = len(number_str)
    
    if num_len > 18:
        return err_limit
        
    if number_str == "0":
        return lang_config["zero"]

    reversed_str = number_str[::-1]
    chunks = []
    
    # Identify active system parameters dynamically
    sys_type = lang_config.get("system", "indian").lower()
    if "japanese" in sys_type or "4" in lang_config.get("qualifiers", {}):
        sys_type = "japanese"
    elif "western" in sys_type or "6" in lang_config.get("qualifiers", {}):
        sys_type = "western"

    # --- PATH A: JAPANESE 4-DIGIT QUAD PROCESSING ---
    if sys_type == "japanese":
        idx = 0
        while idx < num_len:
            block_slice = reversed_str[idx:idx+4][::-1]
            block_val = int(block_slice)
            
            if block_val > 0:
                block_word = convert_japanese_block(block_val, lang_config, script_name)
                qualifier = lang_config["qualifiers"].get(str(idx), "")
                
                if qualifier:
                    chunks.append((idx, f"{block_word} {qualifier}"))
                else:
                    chunks.append((idx, block_word))
            idx += 4

    # --- PATH B: INDIAN & WESTERN STEPPING ---
    else:
        # 1. Base units and tens parsing
        tail_val = int(reversed_str[0:2][::-1])
        tail_word = get_sub100_phrase(tail_val, lang_config, script_name)
        if tail_word:
            chunks.append((0, tail_word))
            
        # 2. Hundreds parsing
        if num_len >= 3:
            hundreds_digit = int(reversed_str[2])
            if hundreds_digit > 0:
                hundreds_word = lang_config["digits"][hundreds_digit]
                hundreds_qualifier = lang_config["qualifiers"]["2"]
                chunks.append((2, f"{hundreds_word} {hundreds_qualifier}"))

        # 3. Dynamic higher scale parsing
        is_western = (sys_type == "western")
        idx = 3
        step = 3 if is_western else 2
        
        while idx < num_len:
            pair_str = reversed_str[idx:idx+step][::-1]
            pair_val = int(pair_str)
            
            if pair_val > 0:
                try:
                    if is_western and pair_val >= 100:
                        hundreds_digit = pair_val // 100
                        tail_digit = pair_val % 100
                        pair_word = f"{lang_config['digits'][hundreds_digit]} {lang_config['qualifiers']['2']}"
                        if tail_digit > 0:
                            pair_word += f" {get_sub100_phrase(tail_digit, lang_config, script_name)}"
                    else:
                        pair_word = get_sub100_phrase(pair_val, lang_config, script_name)
                    
                    qualifier = lang_config["qualifiers"][str(idx)]
                    chunks.append((idx, f"{pair_word} {qualifier}"))
                except KeyError:
                    return f"❌ Position Error: Missing multiplier name tag qualifier for position 10^{idx} inside '{script_name}.json'."
            idx += step

    chunks.sort(key=lambda x: x[0], reverse=True)
    return " ".join([text for _, text in chunks]).strip()
    
if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python NIW_functions.py <Integer_Number> <Script_Name>")
        sys.exit(1)
        
    input_number = sys.argv[1]
    input_script = sys.argv[2]
    
    print(convert_number_to_words(input_number, input_script))
g_exportedScripts = (convert_number_to_words,)