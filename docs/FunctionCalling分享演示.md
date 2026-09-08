# 15 分钟分享：Function Calling 让大模型从"会聊天"到"能干活"

大家好，今天分享的题目叫《Function Calling 让大模型从"会聊天"到"能干活"》。

这个话题来自一个大模型应用项目的实战经验。整场我只想讲一句话：

> **Function Calling 的本质是：模型只负责决定调哪个工具、填什么参数，代码负责真正去执行。**

记住这句话，下面所有内容都围着它转。

---

## 为什么需要它

先把问题说清楚。大模型虽然聪明，但有三件事它天生做不了。

第一，它不知道"现在"。你问它今天几号，它只能编一个，因为它的训练数据里根本没有"当下"这个时刻。

第二，它不会精确计算和查数。算学分、查专业要求这种确定性的东西，它只能靠猜。

第三，它碰不到外部世界。它没法访问数据库，也没法抓网页，更没法调用你系统的业务逻辑。

这三件事，都不可能靠模型自己长出能力来。那工程上怎么解决？

答案就是：**给模型一双"手"，让它能调用我们的代码。** 这双手就是 Function Calling。

这里有个反直觉的地方——它不是让模型真的去执行。而是让模型在回答里返回一张"工具调用申请单"，上面写"我要调用哪个工具、填什么参数"。真正去执行的是我们注册好的代码。

---

## 项目里的工具系统

我拿真实项目来说明。项目里有一套完整的工具系统，按需加载，用起来像装插件。给大家举几个例子。

有一个工具叫 `get_current_datetime`，它负责取当前时间。因为刚才说了，模型不知道"现在"，所以这个工具是给它补上"现在"这个信息的。

有一个叫 `get_major_info`，专门查专业的培养信息，比如这个专业要修多少学分。

还有一个叫 `calculate_credits`，负责算毕业学分差额，你修了多少、还差多少，它一算就出来。

另外还有知识库检索工具，来搜索库里的内容。还有联网的搜索工具和网页抓取工具，能从网上取实时信息。

这里面前几个工具不依赖网络，是离线的，现场跑起来非常稳定。为了确保现场不翻车，我下面都用这些离线工具来演示，不依赖网络。

---

## 工具是怎么注册的

先看给模型加一把新工具要写什么。核心思想是：声明参数 + 真正执行。

```python
class BaseTool:                       # 统一约定：声明参数 + 真干活
    name = ""
    description = ""

    def get_parameters(self):         # 第一步：声明要哪些参数
        ...                           #   return [ToolParameter(name="query",...)]

    def execute(self, **kwargs):      # 第二步：真正去执行
        ...
```

加一把新工具，其实只要做这两件事：告诉系统这个工具有哪些参数，再把我真正想执行的逻辑写进 `execute`。

再往下，系统会把这些工具统一收进一个注册表，并自动生成模型能看懂的格式。

```python
class ToolRegistry:                    # 单例注册表
    _tools = {}
    def register(cls, tool): ...       # 把工具放进去
    def get_schemas(cls):              # 给模型生成工具说明书
        return [t.to_schema() for t in cls._tools.values()]
```

这一手 `get_schemas` 很重要：它把一个 Python 类，自动变成了模型能看懂的 JSON 格式说明书。新工具装进去，说明书自动跟着生成。整体下来，加工具像装插件一样简单。

---

## Agent 主循环：整个框架的心脏

下面这段是核心。先看代码：

```python
for i in range(max_tool_calls):
    response = self._call_llm_with_tools(current_messages, tools)

    # 情况A：模型说"不用工具了" → 直接回最终答案
    if not response.get("tool_calls"):
        return {"answer": response["content"]}

    # 情况B：模型说"我要调工具" → 逐个执行
    for tool_call in response["tool_calls"]:
        result = ToolRegistry.execute_tool(
            tool_call["function"]["name"],
            **json.loads(tool_call["function"]["arguments"]),
        )
        # 关键：把工具结果作为 role="tool" 的消息塞回对话
        current_messages.append({"role": "tool",
                                 "tool_call_id": tool_call["id"],
                                 "content": result})
```

这段几十行，看的其实是一个循环。过程是这样的：每一轮，先让模型看看对话上下文，它给出回应。如果模型说"这些我已经能答了，不用工具"，那就直接返回最终答案，循环结束。这就是第一个 `if` 判断。

如果模型说"我要用工具"，那就进入第二个分支：逐个执行工具，把结果拿回来。这里最关键的只有一行——**把工具结果以 `role="tool"` 的角色塞回对话**。为什么关键？因为只有把结果放回上下文，模型下一轮才能看到它、基于它继续思考。没有这一行，工具结果就白执行了，模型永远是局外人。

然后继续循环，直到模型觉得信息够了，才给最终答案。

看懂这十几行，其实就掌握了所有 Agent 框架的骨架，剩下的只是往骨架里填肉。

---

## 演示脚本是怎么搭的

有同学可能会问，这个演示是怎么跑起来的？它不是凭空造的，就是在这个项目里真实存在的模块上包的。

我把关键的几行拿出来看。脚本里定义了一个假模型，叫 FakeLLM，它不做真正的回答，就干一件事——按顺序蹦出一条条工具调用单。每次被问到，就从计划列表里弹出一条。

```python
class FakeLLM:
    def __init__(self, plan):
        self._plan = list(plan)   # 一句话按顺序蹦出工具调用
    def invoke(self, prompt):
        if not self._plan:
            return "我已经结合工具结果，给出最终回答了。"
        return self._plan.pop(0)
```

那为什么拿一个假模型来代替真模型？两个原因。一个是不依赖网络、不花钱买 key，现场永远不会因为网络或者账号挂掉。另一个是更重要的一点——这个假模型只替我做"这一次该调哪个工具"的决定，**真正干活的，还是项目里那套真实的注册表、真实的主循环、真实的工具执行**。也就是说，我改的只是"谁来下指令"，下面执行链条一个字没动。

然后脚本里就是这样搭起来的：先注册所有内置工具，再把一个真 Agent 拿过来，把刚刚那个假模型塞进去当它的模型用。

```python
register_builtin_tools()
agent = FunctionCallingAgent()
agent.llm = FakeLLM(plan)
result = agent.run("现在几号？")
```

这个 `plan` 就是我给模型预设好的"决策剧本"。比如演示 1 的剧本只写了一条，让模型第一轮就申请调时间工具：

```python
[
    '```tool_call\n{"tool": "get_current_datetime", "args": {}}\n```',
],
```

于是模型第一轮说我不用直接答，我要调 `get_current_datetime`。真实主循环接住这条，真的去执行，把真实时间拿回来。这就是一个完整、真实的闭环——只不过那个"拍板的人"是我提前安排好的。

---

## 现场演示 1：单工具调用

光讲理论不如看真实运行。我写好了一个演示脚本，已经是真实项目里跑通的。运行命令：

```bash
conda activate agentflow
python examples/demo_function_calling.py
```

看第一段输出：

```
② 演示1 · 单工具调用（模型知道它不知道）
    用户提问: 现在几号？
    最终答案: 我已经结合工具结果，给出最终回答了。
    模式: function_calling
    工具调用链:
      -> get_current_datetime({})
         = 2026年08月24日 20:44:13...
```

关键看"工具调用链"这一行。我明明问的是"现在几号"，但模型没有编一个时间出来，而是申请调用了 `get_current_datetime` 这个工具。代码执行后，返回了真实的当前时间。整个过程里，模型一次也没真正执行，它只是动嘴申请，动手的是我的代码。

大家可以想想，如果我不用工具直接问，模型就会编一个"看起来合理"的假时间。而有了 Function Calling，它拿到的就是真实数据。

---

## 现场演示 2：多工具联动

真正精彩的是第二个演示。还是看刚才那个脚本，第二段输出：

```
② 演示2 · 多工具联动（先查专业 → 再算差额，走两轮循环）
    用户提问: 人工智能专业毕业要修到最低学分，我现已修120分，还差多少？
    工具调用链:
      -> get_major_info({'major_name': '人工智能'})
         = 【人工智能专业】... 最低学分: 160 ...
      -> calculate_credits({'major': '人工智能', 'completed_credits': 120})
         = 【人工智能毕业学分要求】... 剩余40 ... 进度75%...
```

我就问了一句话，但模型转了两圈。第一圈，它先调 `get_major_info` 查专业，拿到了最低学分是 160。第二圈，它再调 `calculate_credits`，算出你已修 120、还差 40、进度 75%。

注意这里——它每转一圈，工具结果就被塞回对话一次，正好对应刚才主循环里那几行代码。最终给的数据，是工具查出来的、算出来的，不是模型编出来的。

这就是多步的"思考—行动—迭代"。

简单说明一下：为了现场零翻车，演示脚本里用了一个按计划决策的假模型来替代真实大模型，这样不依赖网络和 API 调用。但注册表、主循环、工具执行，全部是项目里的真实代码，演示的是完完整整的真闭环。

---

## 工程兜底

讲工具调用，不能只讲好看的上层，更要讲安全和兜底。这里有三件事值得关注。

第一，参数校验。模型有时候会填错参数。所以在注册表那层，加了参数校验，比如 `get_major_info` 只认三个专业名，模型要传一个不存在的，就会被挡下来。把不可信的模型输出挡在门口，这是工程底线。

```python
def validate_parameters(self, **kwargs):
    for param in self.get_parameters():
        if param.required and param.name not in kwargs:
            raise ExceptionFactory.validation(f"缺少必需参数: {param.name}")
    return kwargs
```

第二，防死循环。模型如果反复申请调用工具，最后把自己卡在里面，那也麻烦。所以设了一个 `max_tool_calls` 上限，超出就强制收口返回结果。

```python
max_tool_calls = 5            # 上限，防止模型无限申请工具
```

第三，降级协议。并不是所有大模型都原生支持 function calling。所以备了一套文本协议，让模型在回答里用固定的格式声明"我要调哪个工具"，再用正则解析出来，转成标准格式。

```python
# 不支持原生 function calling 的模型，用文本协议约定：
# ```tool_call
# {"tool": "get_major_info", "args": {"major_name": "人工智能"}}
# ```
# 再用正则解析，转成标准 tool_calls
```

有了这套兜底，换底层模型，框架也不用改。

---

## 收尾总结

最后，用三句话收尾。

第一句，本质。Function Calling 就是"模型决策、代码执行"，用一套 Schema 和 tool_calls 把两者边界定死。

第二句，怎么看懂一个 Agent 项目。三步：先看循环怎么组织 tool_calls，再看工具怎么注册成 Schema，最后看有没有降级和参数校验。三步走完，主干就清楚了。

第三句，也是我最想留下的一句。**代码会过时，但这个"模型决策、代码执行"的分工思想不会。**

我今天的分享到这里，谢谢大家。有想问的可以直接提。

---

## 附：演示前检查

- 用 `conda activate agentflow`，不要用 python3128 环境
- 分享前在本机跑通 `python examples/demo_function_calling.py`
- 现场只翻结果讲，不要现场敲代码调试
- 可先录一份运行截图作为备用

## 附：代码索引

| 说明 | 文件 |
|------|------|
| Agent 主循环（tool_calls） | app/agents/function_calling_agent.py |
| 文本协议 + 正则降级 | app/agents/function_calling_agent.py |
| 工具注册表 + Schema | app/tools/base.py |
| 参数校验 | app/tools/base.py |
| 日期时间工具 | app/tools/builtin/legacy.py |
| 专业信息工具 | app/tools/builtin/legacy.py |
| 学分计算工具 | app/tools/builtin/legacy.py |
| 现场演示脚本 | examples/demo_function_calling.py |