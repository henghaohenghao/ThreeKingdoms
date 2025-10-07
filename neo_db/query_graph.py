from neo_db.config import graph,CA_LIST2,similar_words2
from spider.show_profile import get_profile
import codecs
import os
import json
import base64
import os
from langchain_openai import ChatOpenAI

def get_KGQA_answer2(ques):
    """
    通过langchain调用通义千问大模型获取答案，再查询neo4j数据库
    array: 包含用户问题的数组，如["关羽的义兄是谁"]
    """
    # 从输入数组中获取用户问题
    if not ques or len(ques) == 0:
        return [{"error": "未提供问题"}, "", ""]

    question = ques

    try:
        # 导入langchain相关模块
        from langchain.chains import LLMChain
        from langchain.prompts import PromptTemplate

        # 初始化通义千问大模型
        # 注意：需要先设置环境变量DASHSCOPE_API_KEY="你的API密钥"
        llm = ChatOpenAI(model_name = "qwen-plus", openai_api_key = "sk-cba73605c2044fefa6543f3048a3ce18",
        openai_api_base = "https://dashscope.aliyuncs.com/compatible-mode/v1")
        # 创建提示模板，引导模型只返回人物名称
        prompt_template = PromptTemplate(
            input_variables=["question"],
            template="请回答以下问题，只返回人物名称，不要任何解释和额外内容：{question}"
        )

        # 创建LLM链
        chain = LLMChain(llm=llm, prompt=prompt_template)

        # 调用通义千问获取答案
        # 例如问题"关羽的义兄是谁"，模型应返回"刘备"
        answer = chain.run(question).strip()
        print(f"通义千问回答: {answer}")

        # 如果模型返回多个结果，取第一个
        if "、" in answer:
            answer = answer.split("、")[0]
        if "," in answer:
            answer = answer.split(",")[0]

        # 根据大模型返回的答案查询neo4j数据库
        data = graph.run(
            "match(p)-[r]->(n:Person{Name:'%s'}) return  p.Name,r.relation,n.Name,p.cate,n.cate\
            Union all\
            match(p:Person {Name:'%s'}) -[r]->(n) return p.Name, r.relation, n.Name, p.cate, n.cate" % (answer, answer)
        )
        data = list(data)

        # 获取答案人物的头像
        image_base64 = ""
        try:
            with open(f"./spider/images/{answer}.jpg", "rb") as image:
                base64_data = base64.b64encode(image.read())
                image_base64 = str(base64_data).split("'")[1]
        except FileNotFoundError:
            print(f"未找到{answer}的图片")

        # 返回结果：关系数据、人物简介和头像
        return [get_json_data(data), get_profile(answer), image_base64]

    except Exception as e:
        print(f"处理过程出错: {str(e)}")
        return [{"error": str(e)}, "", ""]

def query(name):
    data = graph.run(
    "match(p )-[r]->(n:Person{Name:'%s'}) return  p.Name,r.relation,n.Name,p.cate,n.cate\
        Union all\
    match(p:Person {Name:'%s'}) -[r]->(n) return p.Name, r.relation, n.Name, p.cate, n.cate" % (name,name)
    )
    data = list(data)
    print(data)
    return get_json_data(data)
def get_json_data(data):
    json_data={'data':[],"links":[]}
    d=[]
    
    
    for i in data:
        # print(i["p.Name"], i["r.relation"], i["n.Name"], i["p.cate"], i["n.cate"])
        d.append(i['p.Name']+"_"+i['p.cate'])
        d.append(i['n.Name']+"_"+i['n.cate'])
        d=list(set(d))
    name_dict={}
    count=0
    for j in d:
        j_array=j.split("_")
    
        data_item={}
        name_dict[j_array[0]]=count
        count+=1
        data_item['name']=j_array[0]
        data_item['category']=CA_LIST2[j_array[1]]
        json_data['data'].append(data_item)
    for i in data:
   
        link_item = {}
        
        link_item['source'] = name_dict[i['p.Name']]
        
        link_item['target'] = name_dict[i['n.Name']]
        link_item['value'] = i['r.relation']
        json_data['links'].append(link_item)
    return json_data
# f = codecs.open('./static/test_data.json','w','utf-8')
# f.write(json.dumps(json_data,  ensure_ascii=False))
def get_KGQA_answer(array):
    data_array=[]
    for i in range(len(array)-2):
        if i==0:
            name=array[0]
        else:
            name=data_array[-1]['p.Name']
           
        data = graph.run(
            "match(p)-[r:%s{relation: '%s'}]->(n:Person{Name:'%s'}) return  p.Name,n.Name,r.relation,p.cate,n.cate" % (
                similar_words2[array[i+1]], similar_words2[array[i+1]], name)
        )
       
        data = list(data)
        data_array.extend(data)
        print(data_array)
        print("==="*36)
    with open("./spider/images/"+"%s.jpg" % (str(data_array[-1]['p.Name'])), "rb") as image:
            base64_data = base64.b64encode(image.read())
            b=str(base64_data)
          
    return [get_json_data(data_array), get_profile(str(data_array[-1]['p.Name'])), b.split("'")[1]]
def get_answer_profile(name):
    with open("./spider/images/"+"%s.jpg" % (str(name)), "rb") as image:
        base64_data = base64.b64encode(image.read())
        b = str(base64_data)
    return [get_profile(str(name)), b.split("'")[1]]







