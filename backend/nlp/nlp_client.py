from transformers import pipeline, XLMRobertaTokenizer

class NlpClient:
    def __init__(self):
        self.model_dir = r'D:\Aris\Alice\nlp_model'
        tokenizer = XLMRobertaTokenizer.from_pretrained(self.model_dir)

        self.pipe = pipeline(
            "text-classification",
            model=self.model_dir,
            tokenizer=tokenizer,
            device=-1,
            truncation=True,
            max_length=512
        )

        self.azure_style_map = {
            "positive": "cheerful",
            "negative": "sad",
            "neutral": "general"
        }
        print("---------NLP---------")

    def get_azure(self, content):
        if not content or len(content.strip()) == 0:
            return 'general'

        try:
            res_list = self.pipe(content)
            result = res_list[0]

            raw_label = result['label'].lower()
            score = result['score']

            if score < 0.5:
                return 'general'

            for key, style in self.azure_style_map.items():
                if key in raw_label:
                    return style

            return 'general'

        except Exception as e:
            print(f"NLP 推理出错: {e}")
            return 'general'

nlp_client = NlpClient()
