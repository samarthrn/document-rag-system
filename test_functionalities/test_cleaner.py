from app.services.cleaner import clean_text

temp_text1 = "hello          world"
temp_text2 = "hello world    "

cleaned_text1 = clean_text(temp_text1)
cleaned_text2 = clean_text(temp_text2)

print(cleaned_text1)
print(cleaned_text2)