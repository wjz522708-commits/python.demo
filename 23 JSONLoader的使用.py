from langchain_community.document_loaders import JSONLoader
from openai.types.conversations import text_content

loader = JSONLoader(
    file_path="./data/stus.json",
    # 指定jq schema 路径，这里指定为name字段
    jq_schema=".[].name", # 中括号表示数组，`.`表示当前对象
    text_content = False, # 告诉JSONLoader 我抽取的内容不是字符串
    json_lines=True,# 告诉JSONLoader 我的文件是json lines格式（每行都是一个独立的json对象）
)

document = loader.load()
print(document)
