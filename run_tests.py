# Save as run_tests.py in the main folder
from NIW_functions import convert_number_to_words

# Test a battery of numbers across different structural layout engines
print("Hindi Check   :", convert_number_to_words("12573421", "hindi"))
print("US English    :", convert_number_to_words("12573421", "english-us"))
print("Native Kanji  :", convert_number_to_words("1250000", "japanese"))