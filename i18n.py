import json

class I18N:
    def __init__(self, language='zh'):
        with open(f'locales/{language}.json', 'r', encoding='utf-8') as f:
            self.translations = json.load(f)
    
    def translate(self, key):
        """获取翻译文本"""
        return self.translations.get(key, key)