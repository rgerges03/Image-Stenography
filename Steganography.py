from PIL import Image

def xor_encrypt(message, key):
    encrypted = bytearray()
    key_bytes = key.encode('utf-8')
    message_bytes = message.encode('utf-8')
    
    for i, byte in enumerate(message_bytes):
        # XOR each byte with corresponding key byte (key repeats)
        key_byte = key_bytes[i % len(key_bytes)]
        encrypted_byte = byte ^ key_byte
        encrypted.append(encrypted_byte)
    
    return bytes(encrypted)

def xor_decrypt(encrypted_message, key):
    decrypted = bytearray()
    key_bytes = key.encode('utf-8')
    
    for i, byte in enumerate(encrypted_message):
        key_byte = key_bytes[i % len(key_bytes)]
        decrypted_byte = byte ^ key_byte
        decrypted.append(decrypted_byte)
    
    return bytes(decrypted).decode('utf-8', errors='replace')

def encoder(image_path,output_path,key):
    """
    Analyzes and prints the RGB value for every pixel in an image.
    """
    try:
        with Image.open(image_path).convert('RGB') as img:
            width, height = img.size
            #print(f"Analyzing an image of size: {width}x{height}")
            pixels = [[[0,0,0] for _ in range(width)] for _ in range(height)]
            
            for y in range(height):
                for x in range(width):
                    rgb_value = img.getpixel((x, y))
                    pixels[y][x][0]=rgb_value[0]
                    pixels[y][x][1]=rgb_value[1]
                    pixels[y][x][2]=rgb_value[2]
            #print("Pixel analysis complete.")
            usrMessage = input(f"Please type the message you wish to hide within the image (you are allowed {int(((width * height) * 3) / 8)} charactes): ") 
            while ((len(usrMessage)*8) > (width*height*3)-1):
                usrMessage = input("Please type the a smaller message you wish to hide within the image: ")
            encrypted_message = xor_encrypt(usrMessage, key) 
            bit_array_2d = [[int(bit) for bit in format(byte, '08b')] for byte in encrypted_message]
            colorNum = 0
            pixelWidthNum = 0
            pixelHightNum = 0
            for y in range(len(encrypted_message)):
                for x in range(8):
                    if colorNum==3:
                        colorNum=0
                        pixelWidthNum = pixelWidthNum + 1
                    if pixelWidthNum == width:
                        pixelWidthNum = 0
                        pixelHightNum = pixelHightNum + 1
                    if bit_array_2d[y][x] == 0:
                        pixels[pixelHightNum][pixelWidthNum][colorNum] = pixels[pixelHightNum][pixelWidthNum][colorNum]& ~(1 << 0)
                    if bit_array_2d[y][x] == 1:
                        pixels[pixelHightNum][pixelWidthNum][colorNum] = pixels[pixelHightNum][pixelWidthNum][colorNum]| (1 << 0)
                    colorNum = colorNum + 1
            encoded_image = Image.new("RGB", (width, height))
            for y in range(height):
                for x in range(width):
                    r = pixels[y][x][0]
                    g = pixels[y][x][1]
                    b = pixels[y][x][2]
                    encoded_image.putpixel((x, y), (r, g, b))
                    if y==height-1 and x==width-1:
                        encoded_image.putpixel((x, y), (r, g, len(encrypted_message)))
            encoded_image.save(output_path)
            print(f"Message hidden successfully. New image saved as '{output_path}'.")
    except FileNotFoundError:
        print("Error: Image file not found.")

def decoder(image_path,key):
    try:
        with Image.open(image_path).convert('RGB') as img:
            width, height = img.size
            print(f"Analyzing an image of size: {width}x{height}")
            pixels = [[[0,0,0] for _ in range(width)] for _ in range(height)]
            
            for y in range(height):
                for x in range(width):
                    rgb_value = img.getpixel((x, y))
                    pixels[y][x][0]=rgb_value[0]
                    pixels[y][x][1]=rgb_value[1]
                    pixels[y][x][2]=rgb_value[2]
            #print("Pixel analysis complete.")
            messageBits = []
            colorNum = 0
            pixelWidthNum = 0
            pixelHightNum = 0
            for y in range((pixels[height-1][width-1][2])*8):
                if colorNum == 3:
                    colorNum = 0
                    pixelWidthNum = pixelWidthNum + 1
                if pixelWidthNum == width:
                    pixelWidthNum = 0
                    pixelHightNum = pixelHightNum + 1
                messageBits.append(pixels[pixelHightNum][pixelWidthNum][colorNum] & 1)
                colorNum = colorNum + 1
            binary_string = "".join(str(bit) for bit in messageBits)
            encrypted_message = bytearray()
            for i in range(0, len(binary_string), 8):
                byte_string = binary_string[i:i+8]
                if len(byte_string) == 8:
                    byte_value = int(byte_string, 2)
                    encrypted_message.append(byte_value)
            decrypted_message = xor_decrypt(encrypted_message, key)
            print(decrypted_message)

            
    except FileNotFoundError:
        print("Error: Image file not found.")

# --- Example usage ---
while True:
    usrChoice = input(f"Enter 1 for encoding a message, 2 for decoding a message, or q to quit: ")
    if usrChoice == "1":
        ogFile = input("Enter the image path you wish to hide a message in (including file extension): ")
        outputFile = input("Enter the output image path (including file extension, preferably .png): ")
        key = input("Enter the encryption key: ")
        encoder(ogFile,outputFile,key)
    elif usrChoice == "2":
        inputFile = input("Enter the image path you wish to decode (including file extension): ")
        key = input("Enter the decryption key: ")
        decoder(inputFile,key)
    elif usrChoice.lower() == "q":
        break