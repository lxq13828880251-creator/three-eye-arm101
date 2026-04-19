from PIL import Image, ImageDraw, ImageFont, ImageFilter

# 创建一个新的图片，大小为800x1200像素（模拟70*110 CM，添加一些边距）
img = Image.new('RGB', (800, 1200), color='#222222')
draw = ImageDraw.Draw(img)

# 绘制背景的光影效果
# 绘制左侧的渐变光效
for i in range(0, 400, 10):
    alpha = int(255 * (1 - i/400))
    draw.rectangle([(0, 0), (i, 1200)], fill=(100, 100, 100, alpha), outline=None)

# 绘制悬浮的礼拜毯
# 绘制礼拜毯的阴影
draw.ellipse([(150, 1050), (650, 1150)], fill='#000000', outline=None)

# 绘制礼拜毯的外框
draw.rectangle([100, 100, 700, 1000], fill='#8B4513', outline='#654321', width=15)

# 绘制礼拜毯的中心区域（使用第二张图片的图案）
draw.rectangle([150, 150, 650, 950], fill='#800020')

# 绘制中心区域的装饰图案
# 绘制拱门形状
draw.polygon([(400, 150), (200, 450), (600, 450)], fill='#D2B48C')

# 绘制几何图案（模拟第二张图片的漩涡图案）
for i in range(0, 250, 15):
    draw.ellipse([(400 - i, 650 - i), (400 + i, 650 + i)], outline='#D2B48C')

# 绘制顶部的装饰元素
draw.ellipse([(380, 170), (420, 210)], fill='#D2B48C')
draw.ellipse([(280, 230), (320, 270)], fill='#D2B48C')
draw.ellipse([(480, 230), (520, 270)], fill='#D2B48C')

# 绘制边框的砖图案
for x in range(150, 650, 25):
    for y in range(150, 950, 25):
        draw.rectangle([(x, y), (x+20, y+20)], fill='#8B4513', outline='#654321')

# 绘制礼拜毯的流苏
def draw_fringe(x, y, length):
    for i in range(0, 20):
        draw.line([(x + i*3, y), (x + i*3, y + length)], fill='#654321', width=1)

# 绘制顶部和底部的流苏
draw_fringe(100, 85, 30)
draw_fringe(100, 1000, 30)

# 添加尺寸文本
try:
    font = ImageFont.truetype('arial.ttf', 40)
except IOError:
    font = ImageFont.load_default()

draw.text((50, 1050), '70 * 110 CM', fill='white', font=font)

# 保存图片
img.save('prayer_mat_combined.jpg')

print("Prayer mat created successfully!")
