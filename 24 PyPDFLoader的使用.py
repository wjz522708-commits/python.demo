from langchain_community.document_loaders import PyPDFLoader

loader = PyPDFLoader(
    file_path="./data/demo.pdf",
    mode="page"
)

docs = loader.load()
print(f"一共读取到 {len(docs)} 个Document")
for doc in docs:
    print("====页面内容====")
    print(doc.page_content)
    print(doc.metadata) # metadata包含page页码、source文件路径
