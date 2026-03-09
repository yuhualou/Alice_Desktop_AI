# Alice_Desktop_AI
基于《蔚蓝档案》中天童爱丽丝的同人交互项目，采用混合架构：云端 API与本地 Ollama 部署相结合，实现SST -> LLM -> NLP -> TTS流水架构,图片则是用的PyQt显示
## 核心组件与依赖
- **本地 LLM**: 使用 [Ollama](https://ollama.com/) 运行 `Qwen-2.5:3b`，采用RAG的方法微调
- **本地 NLP**: 使用twitter-xlm-roberta-base-sentiment的本地模型
- **语义检索**: `FAISS` 向量数据库 + `Sentence-Transformers` 进行人设匹配。
- **语音服务 (API)**: 接入 `Azure Cognitive Services Speech SDK` (STT 语音转文字 / TTS 语音合成)。

## 启动
- **.env配置**:配置SPEECH_KEY和SPEECH_REGION即可，分别是apikey和地区
- **PyQt显示配置**:  
1.根据人物的情感分类创建sad.png，cheerful.png，general.png三种立绘放置于static/images中，用于显示人物在桌面  
2.录制声音部分需要搭配，talk_start.gif作为录制过程中显示的图片，talk_static.png作为准备录制显示的图片
- **bat部分**:用于一口气把所有要用的进程开启，等待所有进程准备完全便可以使用