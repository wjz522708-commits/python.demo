from langchain_core.prompts import PromptTemplate
from langchain_core.prompts import FewShotPromptTemplate
from langchain_core.prompts import ChatPromptTemplate

template = PromptTemplate.from_template("我的邻居是：{lastname}，最喜欢：{hobby}")

# .format() 方法：直接返回字符串
res = template.format(lastname="张大明", hobby="钓鱼")
print(res, type(res))

# .invoke() 方法：LangChain标准调用，返回PromptValue对象
res2 = template.invoke({"lastname": "周杰伦", "hobby": "唱歌"})
print(res2, type(res2))
