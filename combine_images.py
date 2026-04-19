from PIL import Image
import requests
from io import BytesIO

# 从URL下载第一张图片（背景）
url1 = 'https://i.imgur.com/example1.jpg'
response1 = requests.get(url1, verify=False)
img1 = Image.open(BytesIO(response1.content))

# 从URL下载第二张图片（礼拜毯）
url2 = 'https://i.imgur.com/example2.jpg'
response2 = requests.get(url2, verify=False)
img2 = Image.open(BytesIO(response2.content))

# 检查图片是否成功读取
if img1 is None or img2 is None:
    print("Error: Could not read images")
    exit()

# 调整第二张图片的大小以匹配第一张图片的比例
img2_resized = img2.resize(img1.size)

# 创建一个新的图像，用于合成
result = Image.new('RGB', img1.size)

# 将第一张图片作为背景
result.paste(img1, (0, 0))

# 将第二张图片（礼拜毯）粘贴到背景上，使用透明度
# 这里使用简单的叠加方式，实际应用中可能需要更复杂的混合模式
result.paste(img2_resized, (0, 0), img2_resized.convert('RGBA'))

# 保存结果
result.save('combined_prayer_mat.jpg')

print("Images combined successfully!")
