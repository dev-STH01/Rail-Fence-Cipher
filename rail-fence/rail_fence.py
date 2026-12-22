def validate_key(rails):

    # Check the type
    try:
       # Convert the user's input text to a number
       rails_int = int(rails)

    except (ValueError, TypeError):
       raise ValueError("Number of rails must be an integer")

    # Check the range: the key must be between 2 and 20
    if rails_int < 2 or rails_int > 20:
     raise ValueError("Numbers of rails must be between 2 and 20")

    return rails_int
       

def encrypt(plain_text, rails):
   # Validate the input
   rails = validate_key(rails)
# Check that the plaintext is a string
   if not isinstance(plain_text, str):
     raise TypeError("The plaintext must be String") 

# If the text is empty, return an empty string
   if len(plain_text) == 0:
    return ""
# The text must be longer than the number of rails
   if rails >= len(plain_text):
    return plain_text
   

   # list of rails 
   rails_list = [""] * rails
   row = 0 # index of thr current rail (line)
   direction = 1 # going down = 1 , going up = -1

   for char in plain_text:
   # Add the character to the current rail
       rails_list[row] = rails_list[row] + char

       if row == 0:
        direction = 1
    
       elif row == rails - 1:
        direction = -1

       row = row + direction

# join the rails to produce the final text
   cipher_text = "".join(rails_list)
   return cipher_text

# Decrypts the encrypted text using the specified number of rails.
def decrypt(cipher_text, rails):
    # Validate the number of rails
   rails = validate_key(rails)

   # Check the input and handle empty text
   if not isinstance(cipher_text, str):
       raise TypeError("The cipher text must be String")
   if len(cipher_text) ==0:
      return ""
   if rails >= len(cipher_text):
       return cipher_text
   n= len(cipher_text)

   # Generate the zigzag pattern
   pattern= []
   row= 0
   direction= 1

   for i in range(n):
      pattern.append(row)

      if row == 0:
         direction= 1
      elif row == rails -1:
         direction= -1
      row= row + direction

   # Count the characters in each rail
   counts= [0] * rails
   for r in pattern:
      counts[r]= counts[r] + 1

   # Divide the cipher text into rail parts
   rails_parts= []
   index= 0
   for count in counts:
      rails_parts.append(cipher_text[index: index + count])
      index= index + count

   # Reconstruct the original text
   positions= [0] * rails
   result= []
   for r in pattern:
      char = rails_parts[r][positions[r]]
      result.append(char)
      positions[r]= positions[r] + 1

   return "".join(result)
