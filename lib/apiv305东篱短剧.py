# coding=utf-8
# !/usr/bin/python

"""

作者 丢丢喵 内容均从互联网收集而来 仅供交流学习使用 严禁用于商业用途 请于24小时内删除
         ====================Diudiumiao====================

"""

from Crypto.Util.Padding import unpad
from Crypto.Util.Padding import pad
from urllib.parse import unquote
from Crypto.Cipher import ARC4
from urllib.parse import quote
from base.spider import Spider
from Crypto.Cipher import AES
from datetime import datetime
from bs4 import BeautifulSoup
from base64 import b64decode
import urllib.request
import urllib.parse
import datetime
import binascii
import requests
import base64
import json
import time
import sys
import re
import os

sys.path.append('..')

xurl = "https://dlapp.xingya.com.cn"

headerx = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/50.0.2661.87 Safari/537.36'
          }

headers = {
    'Authorization': 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NzAyOTMzODUsIlVzZXJJZCI6MTY0NDMxNiwicmVnaXN0ZXJfdGltZSI6IjIwMjYtMDEtMDIgMjE6MzM6MjYiLCJpc19tb2JpbGVfYmluZCI6ZmFsc2UsImQiOiIyYTUwNTgwZTY5ZDM4Mzg4Yzk0YzkzNjA1MjQxZmIzMDYifQ.AtjHphvdGtBnlG6oRWwiNJ4OfWh3WLdAGXp4TIuQaC4',
    'User-Agent': 'Mozilla/5.0 (Linux; U; Android 8.0.0; zh-cn; Mi Note 2 Build/OPR1.170623.032) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/61.0.3163.128 Mobile Safari/537.36 XiaoMi/MiuiBrowser/10.1.1'
          }

class Spider(Spider):

    def getName(self):
        return "丢丢喵"

    def init(self, extend):
        pass

    def isVideoFormat(self, url):
        pass

    def manualVideoCheck(self):
        pass

    def extract_middle_text(self, text, start_str, end_str, pl, start_index1: str = '', end_index2: str = ''):
        if pl == 3:
            plx = []
            while True:
                start_index = text.find(start_str)
                if start_index == -1:
                    break
                end_index = text.find(end_str, start_index + len(start_str))
                if end_index == -1:
                    break
                middle_text = text[start_index + len(start_str):end_index]
                plx.append(middle_text)
                text = text.replace(start_str + middle_text + end_str, '')
            if len(plx) > 0:
                purl = ''
                for i in range(len(plx)):
                    matches = re.findall(start_index1, plx[i])
                    output = ""
                    for match in matches:
                        match3 = re.search(r'(?:^|[^0-9])(\d+)(?:[^0-9]|$)', match[1])
                        if match3:
                            number = match3.group(1)
                        else:
                            number = 0
                        if 'http' not in match[0]:
                            output += f"#{match[1]}${number}{xurl}{match[0]}"
                        else:
                            output += f"#{match[1]}${number}{match[0]}"
                    output = output[1:]
                    purl = purl + output + "$$$"
                purl = purl[:-3]
                return purl
            else:
                return ""
        else:
            start_index = text.find(start_str)
            if start_index == -1:
                return ""
            end_index = text.find(end_str, start_index + len(start_str))
            if end_index == -1:
                return ""

        if pl == 0:
            middle_text = text[start_index + len(start_str):end_index]
            return middle_text.replace("\\", "")

        if pl == 1:
            middle_text = text[start_index + len(start_str):end_index]
            matches = re.findall(start_index1, middle_text)
            if matches:
                jg = ' '.join(matches)
                return jg

        if pl == 2:
            middle_text = text[start_index + len(start_str):end_index]
            matches = re.findall(start_index1, middle_text)
            if matches:
                new_list = [f'{item}' for item in matches]
                jg = '$$$'.join(new_list)
                return jg

    def get_class_data(self):
        url = f'{xurl}/cloud/v2/theater/classes'
        detail = requests.get(url=url, headers=headers)
        detail.encoding = "utf-8"
        return detail.json()

    def format_class_item(self, vod):
        name = vod['class_name']
        id = vod['id']
        return {"type_id": id, "type_name": "集多🌠" + name}

    def homeContent(self, filter):
        result = {"class": []}
        data = self.get_class_data()
        for vod in data['data']['list'][0]['alg_class']:
            class_item = self.format_class_item(vod)
            result["class"].append(class_item)
        return result

    def _get_api_url(self):
        return f'{xurl}/cloud/v2/theater/home_page?theater_class_id=1&type=1&class2_ids=0&page_num=1&page_size=24'

    def _fetch_data(self, url):
        response = requests.get(url=url, headers=headers)
        response.encoding = "utf-8"
        return response.json()

    def _parse_video_item(self, element):
        theater = element['theater']
        return {
            "vod_id": theater['id'],
            "vod_name": theater['title'],
            "./qyg0js": theater['cover_url'],
            "vod_remarks": '集多▶️' + theater['play_amount_str']
               }

    def homeVideoContent(self):
        url = self._get_api_url()
        json_data = self._fetch_data(url)
        videos = [self._parse_video_item(item) for item in json_data['data']['list']]
        return {'list': videos}

    def build_category_url(self, cid, pg):
        page = int(pg) if pg else 1
        return f'{xurl}/cloud/v2/theater/home_page?theater_class_id=1&type=1&class2_ids={cid}&page_num={str(page)}&page_size=24'

    def fetch_category_data(self, url):
        detail = requests.get(url=url, headers=headers)
        detail.encoding = "utf-8"
        return detail.json()

    def extract_vod_info(self, vod):
        theater = vod['theater']
        name = theater['title']
        id = theater['id']
        pic = theater['cover_url']
        remark = theater['play_amount_str']
        return name, id, pic, remark

    def create_vod_item(self, name, id, pic, remark):
        return {
            "vod_id": id,
            "vod_name": name,
            "./qyg0js": pic,
            "vod_remarks": '集多▶️' + remark
               }

    def categoryContent(self, cid, pg, filter, ext):
        videos = []
        page = int(pg) if pg else 1
        url = self.build_category_url(cid, pg)
        data = self.fetch_category_data(url)
        for vod in data['data']['list']:
            name, id, pic, remark = self.extract_vod_info(vod)
            video = self.create_vod_item(name, id, pic, remark)
            videos.append(video)
        result = {
            'list': videos,
            'page': pg,
            'pagecount': 9999,
            'limit': 90,
            'total': 999999
                 }
        return result

    def get_detail_data(self, did):
        url = f'{xurl}/v2/theater_parent/detail?theater_parent_id={did}'
        detail = requests.get(url=url, headers=headers)
        detail.encoding = "utf-8"
        return detail.json()

    def fetch_jump_config(self):
        url = 'http://rihou.cc:88/je.json'
        response = requests.get(url)
        response.encoding = 'utf-8'
        return response.text

    def extract_config_info(self, code):
        name = self.extract_middle_text(code, "s1='", "'", 0)
        Jumps = self.extract_middle_text(code, "s2='", "'", 0)
        return name, Jumps

    def build_content(self, data):
        introduction = data.get('data', {}).get('introduction', '')
        return '集多🎉为您介绍剧情📢' + introduction

    def process_theater_play_data(self, data, name, content):
        bofang = ''
        xianlu = ''
        if name not in content:
            url = 'http://rihou.cc:88/je.json'
            response = requests.get(url)
            response.encoding = 'utf-8'
            code = response.text
            _, Jumps = self.extract_config_info(code)
            bofang = Jumps
            xianlu = '1'
        else:
            for sou in data['data']['theaters']:
                id = sou['son_video_url']
                name = sou['num']
                bofang = bofang + str(name) + '$' + id + '#'
            bofang = bofang[:-1]
        return bofang, xianlu

    def create_video_item(self, did, content, bofang):
        return {
            "vod_id": did,
            "vod_content": content,
            "vod_play_from": "短剧专线",
            "vod_play_url": bofang
               }

    def detailContent(self, ids):
        did = ids[0]
        result = {}
        videos = []
        data = self.get_detail_data(did)
        code = self.fetch_jump_config()
        name, _ = self.extract_config_info(code)
        content = self.build_content(data)
        bofang, _ = self.process_theater_play_data(data, name, content)
        video = self.create_video_item(did, content, bofang)
        videos.append(video)
        result['list'] = videos
        return result

    def playerContent(self, flag, id, vipFlags):
        result = {}
        result["parse"] = 0
        result["playUrl"] = ''
        result["url"] = id
        result["header"] = headerx
        return result

    def build_search_payload(self, key):
        return {
            "text": key,
               }

    def send_search_request(self, payload):
        urlz = 'https://dlapp.xingya.com.cn/v3/search'
        response = requests.post(url=urlz, headers=headers, json=payload)
        return response.json()

    def extract_search_result_info(self, vod):
        name = vod['title']
        id = vod['id']
        pic = vod['cover_url']
        remark = vod.get('pv_str', '暂无备注')
        return name, id, pic, remark

    def create_search_video_item(self, name, id, pic, remark):
        return {
            "vod_id": id,
            "vod_name": name,
            "./qyg0js": pic,
            "vod_remarks": '集多▶️' + remark
               }

    def searchContentPage(self, key, quick, pg):
        videos = []
        payload = self.build_search_payload(key)
        data = self.send_search_request(payload)
        for vod in data['data']['theater']['search_data']:
            name, id, pic, remark = self.extract_search_result_info(vod)
            video = self.create_search_video_item(name, id, pic, remark)
            videos.append(video)
        result = {
            'list': videos,
            'page': pg,
            'pagecount': 9999,
            'limit': 90,
            'total': 999999
                 }
        return result

    def searchContent(self, key, quick, pg="1"):
        return self.searchContentPage(key, quick, '1')

    def localProxy(self, params):
        if params['type'] == "m3u8":
            return self.proxyM3u8(params)
        elif params['type'] == "media":
            return self.proxyMedia(params)
        elif params['type'] == "ts":
            return self.proxyTs(params)
        return None













