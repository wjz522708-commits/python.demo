from langchain_core.prompts import PromptTemplate, FewShotPromptTemplate
from langchain_community.llms.tongyi import Tongyi
# 1. 定义每个样例的模板
example_template = PromptTemplate.from_template("单词: {word}, 反义词: {antonym}")

# 2. 少样本示例数据：列表嵌套字典
examples_data = [
    {"word": "大", "antonym": "小"},
    {"word": "上", "antonym": "下"}
]

# 3. 构建FewShotPromptTemplate 少样本提示模板
few_shot_template = FewShotPromptTemplate(
    example_prompt=example_template,    # 每个示例用什么模板渲染
    examples=examples_data,             # 提供的少量示例
    prefix="告知我单词的反义词，我提供如下的示例：", # 示例开头文字
    suffix="基于前面的示例告知我，{input_word}的反义词是？", # 示例结尾，带待预测变量
    input_variables=['input_word']      # 声明后缀里需要传入的变量
)

# 4. 渲染完整prompt
prompt_text = few_shot_template.invoke(input={"input_word": "左"}).to_string()
print(prompt_text)

model = Tongyi(model="qwen-max")

print(model.invoke(input=prompt_text))