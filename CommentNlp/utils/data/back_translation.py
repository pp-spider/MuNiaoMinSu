from google_trans_new import google_translator
import pandas as pd


def back_trans(text_list, lang):
    translator = google_translator()

    # Step 1: 翻译到目标语言
    for i in range(len(lang)):
        src_lang = lang[i]
        tgt_lang = lang[i + 1]
        text_list = translator.translate(text_list, lang_src=src_lang, lang_tgt=tgt_lang)
        if tgt_lang == 'zh-cn':
            break
        # else:
        #     print(f"翻译中间结果({tgt_lang})：", text_list)

    return text_list


def run():
    data = pd.read_csv('../../data/data_2.csv', encoding='utf-8')
    try:
        for i in range(140, data.shape[0]):
            text = back_trans(data.iloc[i, 0], lang=t_l)
            data.iloc[i, 0] = text
            print(text)
    except Exception:
        data.to_csv('./data6/data_2_.csv', index=False, encoding='utf-8')
    data.to_csv('./data6/data_2_.csv', index=False, encoding='utf-8')


if __name__ == '__main__':
    t_l = ['zh-cn', 'en', 'zh-cn']
    run()
