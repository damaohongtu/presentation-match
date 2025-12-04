"""Generate test data: PPT and transcript"""
import sys
from pathlib import Path
from datetime import datetime

# Set UTF-8 encoding for output
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Create test data directory
test_dir = Path("test_data")
test_dir.mkdir(exist_ok=True)

print("Generating test data...")

# 1. 生成测试PPT
try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    
    prs = Presentation()
    
    # 幻灯片1：标题页
    slide1 = prs.slides.add_slide(prs.slide_layouts[0])
    title1 = slide1.shapes.title
    subtitle1 = slide1.placeholders[1]
    title1.text = "人工智能发展趋势"
    subtitle1.text = "2024年度报告"
    
    # 幻灯片2：介绍
    slide2 = prs.slides.add_slide(prs.slide_layouts[1])
    title2 = slide2.shapes.title
    content2 = slide2.placeholders[1]
    title2.text = "第一部分：概述"
    content2.text = "人工智能技术正在快速发展，深刻影响着我们的生活和工作方式。\n\n本报告将介绍AI技术的最新发展趋势和应用场景。"
    
    # 幻灯片3：技术发展
    slide3 = prs.slides.add_slide(prs.slide_layouts[1])
    title3 = slide3.shapes.title
    content3 = slide3.placeholders[1]
    title3.text = "第二部分：技术发展"
    content3.text = "大语言模型技术取得了突破性进展。\n\nGPT、Claude等模型展现了强大的理解和生成能力。\n\n多模态AI技术也在快速发展。"
    
    # 幻灯片4：应用场景
    slide4 = prs.slides.add_slide(prs.slide_layouts[1])
    title4 = slide4.shapes.title
    content4 = slide4.placeholders[1]
    title4.text = "第三部分：应用场景"
    content4.text = "AI在多个领域都有广泛应用：\n\n1. 自然语言处理\n2. 计算机视觉\n3. 语音识别\n4. 推荐系统"
    
    # 幻灯片5：挑战与机遇
    slide5 = prs.slides.add_slide(prs.slide_layouts[1])
    title5 = slide5.shapes.title
    content5 = slide5.placeholders[1]
    title5.text = "第四部分：挑战与机遇"
    content5.text = "AI发展面临的主要挑战：\n\n- 数据隐私和安全\n- 算法偏见\n- 技术伦理问题\n\n但同时也带来了巨大的机遇。"
    
    # 幻灯片6：总结
    slide6 = prs.slides.add_slide(prs.slide_layouts[1])
    title6 = slide6.shapes.title
    content6 = slide6.placeholders[1]
    title6.text = "总结"
    content6.text = "人工智能技术将继续快速发展。\n\n我们需要关注技术发展，同时也要重视伦理和安全问题。\n\n感谢大家的聆听！"
    
    ppt_path = test_dir / "test_presentation.pptx"
    prs.save(str(ppt_path))
    print(f"PPT file generated: {ppt_path}")
    
except ImportError:
    print("Warning: python-pptx not installed, skipping PPT generation")
except Exception as e:
    print(f"Error generating PPT: {e}")

# 2. 生成测试语音文本（带时间戳）
transcript_with_timestamp = """[00:00:00]
大家好，欢迎来到今天的演讲。今天我要讲的主题是人工智能发展趋势。

[00:00:30]
首先，让我来介绍一下本次报告的主要内容。人工智能技术正在快速发展，深刻影响着我们的生活和工作方式。本报告将介绍AI技术的最新发展趋势和应用场景。

[00:01:30]
接下来，我们来看看技术发展方面的情况。大语言模型技术取得了突破性进展。GPT、Claude等模型展现了强大的理解和生成能力。同时，多模态AI技术也在快速发展。

[00:02:30]
现在让我们看看AI的应用场景。AI在多个领域都有广泛应用，包括自然语言处理、计算机视觉、语音识别和推荐系统等。

[00:03:30]
当然，AI发展也面临一些挑战。主要包括数据隐私和安全、算法偏见以及技术伦理问题。但同时也带来了巨大的机遇。

[00:04:30]
最后，让我来总结一下。人工智能技术将继续快速发展。我们需要关注技术发展，同时也要重视伦理和安全问题。感谢大家的聆听！
"""

transcript_path = test_dir / "test_transcript_with_timestamp.txt"
with open(transcript_path, 'w', encoding='utf-8') as f:
    f.write(transcript_with_timestamp)
print(f"Transcript with timestamp generated: {transcript_path}")

# 3. 生成测试语音文本（不带时间戳）
transcript_simple = """大家好，欢迎来到今天的演讲。今天我要讲的主题是人工智能发展趋势。

首先，让我来介绍一下本次报告的主要内容。人工智能技术正在快速发展，深刻影响着我们的生活和工作方式。本报告将介绍AI技术的最新发展趋势和应用场景。

接下来，我们来看看技术发展方面的情况。大语言模型技术取得了突破性进展。GPT、Claude等模型展现了强大的理解和生成能力。同时，多模态AI技术也在快速发展。

现在让我们看看AI的应用场景。AI在多个领域都有广泛应用，包括自然语言处理、计算机视觉、语音识别和推荐系统等。

当然，AI发展也面临一些挑战。主要包括数据隐私和安全、算法偏见以及技术伦理问题。但同时也带来了巨大的机遇。

最后，让我来总结一下。人工智能技术将继续快速发展。我们需要关注技术发展，同时也要重视伦理和安全问题。感谢大家的聆听！
"""

transcript_simple_path = test_dir / "test_transcript_simple.txt"
with open(transcript_simple_path, 'w', encoding='utf-8') as f:
    f.write(transcript_simple)
print(f"Simple transcript generated: {transcript_simple_path}")

print("\nTest data generation completed!")
print(f"Test files location: {test_dir.absolute()}")

