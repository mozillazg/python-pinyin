# -*- coding: utf-8 -*-
"""最大正向匹配分词"""
from pypinyin.constants import PHRASES_DICT


class Seg(object):
    """正向最大匹配分词

    :type prefix_set: PrefixSet
    :param no_non_phrases: 是否严格按照词语分词，不允许把非词语的词当做词语进行分词
    :type no_non_phrases: bool
    """

    def __init__(self, prefix_set, no_non_phrases=False):
        self._prefix_set = prefix_set
        self._no_non_phrases = no_non_phrases
        self._trained_words = set()

    def cut(self, text):
        """分词

        严格模式下，如果剩余文本恰好是某个更长词语的前缀、但其本身不是词语，
        会跳过一个字符后继续匹配，避免遗漏后续文本中的词语；非严格模式保持原有行为。

        :param text: 待分词的文本
        :yield: 单个词语
        """
        if not text:
            return

        # 用下标推进，避免每切出一个词都复制整段剩余文本。
        start = 0
        size = len(text)
        while start < size:
            end = start + 1
            last_valid_word = None
            while end <= size:
                word = text[start:end]
                if word not in self._prefix_set:
                    break
                if (not self._no_non_phrases or word in PHRASES_DICT
                        or word in self._trained_words):
                    last_valid_word = word
                end += 1

            if last_valid_word is None:
                # 未匹配到有效词语时只跳过一个字，保留后续匹配机会。
                yield text[start]
                start += 1
            else:
                yield last_valid_word
                start += len(last_valid_word)

    def train(self, words):
        """训练分词器

        严格模式下也会识别显式训练的完整词语，不会将其前缀视为词语。

        :param words: 词语列表
        """
        def iter_words():
            for word in words:
                if self._no_non_phrases and word not in PHRASES_DICT:
                    self._trained_words.add(word)
                yield word

        self._prefix_set.train(iter_words())


class PrefixSet(object):
    def __init__(self):
        self._set = set()

    def train(self, word_s):
        """更新 prefix set

        :param word_s: 词语库列表
        :type word_s: iterable
        :return: None
        """
        for word in word_s:
            # 把词语的每个前缀更新到 prefix_set 中
            for index in range(len(word)):
                self._set.add(word[:index + 1])

    def __contains__(self, key):
        return key in self._set


p_set = PrefixSet()
p_set.train(PHRASES_DICT.keys())

#: 基于内置词库的最大正向匹配分词器。使用:
#:
#: .. code-block:: python
#:
#:     >>> from pypinyin.contrib.mmseg import seg
#:     >>> text = '你好，我是中国人，我爱我的祖国'
#:     >>> seg.cut(text)
#:     <generator object Seg.cut at 0x10b2df2b0>
#:     >>> list(seg.cut(text))
#:     ['你好', '，', '我', '是', '中国人', '，', '我', '爱',
#:      '我的', '祖', '国']
#:     >>> seg.train(['祖国', '我是'])
#:     >>> list(seg.cut(text))
#:     ['你好', '，', '我是', '中国人', '，', '我', '爱',
#:      '我的', '祖国']
#:     >>>
seg = Seg(p_set, no_non_phrases=True)


def retrain(seg_instance):
    """重新使用内置词典训练 seg_instance。

    比如在增加自定义词语信息后需要调用这个模块重新训练分词器

    :type seg_instance: Seg
    """
    seg_instance.train(PHRASES_DICT.keys())
