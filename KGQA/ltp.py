# -*- coding: utf-8 -*-
import pyltp 
import os
LTP_DATA_DIR = 'E:/BaiduNetdiskDownload/ltp-models/3.4.0/ltp_data_v3.4.0/ltp_data_v3.4.0'  # ltp模型目录的路径


def cut_words(words):
    seg_model_path = os.path.join(LTP_DATA_DIR, 'cws.model')#分词模型
    segmentor = pyltp.Segmentor(seg_model_path)
    # segmentor.load(seg_model_path)
    words = segmentor.segment(words)
    array_str="|".join(words)
    array=array_str.split("|")
    segmentor.release()
    return array


def words_mark(array):

    # 词性标注模型路径，模型名称为`pos.model`
    pos_model_path = os.path.join(LTP_DATA_DIR, 'pos.model')#词性标注模型
    postagger = pyltp.Postagger(pos_model_path)  # 初始化实例
    # postagger.load(pos_model_path)  # 加载模型
    postags = postagger.postag(array)  # 词性标注
    pos_str=' '.join(postags)
    pos_array=pos_str.split(" ")
    postagger.release()  # 释放模型
    return pos_array

def get_target_array(words):
    target_pos=['nh','n'] #nh:人名 n：一般名词
    target_array=[]
    seg_array=cut_words(words)
    pos_array = words_mark(seg_array)
    for i in range(len(pos_array)):
        if pos_array[i] in target_pos:
            target_array.append(seg_array[i])
    target_array.append(seg_array[1])
    print(target_array)
    return target_array





