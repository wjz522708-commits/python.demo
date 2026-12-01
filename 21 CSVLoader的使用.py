from langchain_community.document_loaders import CSVLoader

loader = CSVLoader(
    file_path="./data/stu.csv",# 指定文件路径
    csv_args={
        "delimiter": ",",# 指定分隔符
        "quotechar": '"' ,# 指定带有分隔符文本的引号包围是单引号还是双引号
        # 如果csv本身有表头，不要写fieldnames；无表头才使用
        "fieldnames": ["a", "b", "c"] # 指定字段名称
            },
    encoding="utf-8" # 指定编码为utf-8
)

#11111111
# 批量加载 .load() -> [Document, Document, ...]
# documents = loader.load()
#
# for document in documents:
#     print(document.page_content)

#2222222222
# 懒加载 .lazy_load() → 返回迭代器[Document]
for document in loader.lazy_load():
    print(document)
