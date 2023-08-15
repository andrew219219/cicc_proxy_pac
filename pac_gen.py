import base64
import os

import requests
from jinja2 import Environment, FileSystemLoader

bjproxy = 'bjproxy2.cicc.group:8080'
hkproxy = 'hkproxy.cicc.group:8080'


class GfwListTxtBuilder:
    '''
        负责下载并创建GfwList.txt文件
    '''

    def __init__(self,
                 gfw_list_url='https://raw.githubusercontent.com/gfwlist/gfwlist/master/gfwlist.txt',
                 gfw_list_proxy=None,
                 output_file='.cache/gfwlist.txt',
                 force_download=False):
        self.gfw_list_url = gfw_list_url
        self.gfw_list_proxy = gfw_list_proxy
        self.output_file = output_file
        self.force_download = force_download

    def build(self):
        cache_not_exist = not os.path.exists(self.output_file)

        if self.force_download or cache_not_exist:
            response = requests.get(self.gfw_list_url, proxies=self.gfw_list_proxy)
            gfw_list = base64.b64decode(response.content).decode('utf-8')
            with open(self.output_file, 'w') as file:
                file.write(gfw_list)
        else:
            print('Cache Hit. Skip download!!!')

        return os.path.abspath(self.output_file)


class PacFileBuilder:
    '''通过模板加载PAC文件'''

    def __init__(self, pac_template, pac_file, default_proxy):
        self.pacBody = []
        self.pac_template = pac_template
        self.pac_file = pac_file
        self.default_proxy = default_proxy

    def add_host(self, host, proxy):
        self.pacBody.append((host, proxy))

    def add_gfw_file(self, gfw_file):
        if not os.path.exists(gfw_file):
            print('gfw file is not exist!')
        else:
            with open(f'{gfwListFile}') as file:
                gwf_file_content_arr = file.read().splitlines()
                gfw_host = [x[2:] for x in gwf_file_content_arr if x.startswith('||')]
                for host in gfw_host:
                    self.add_host(host, hkproxy)

    def build(self):
        loader = FileSystemLoader('./')
        env = Environment(loader=loader, trim_blocks=True, lstrip_blocks=True)
        template = env.get_template(self.pac_template)
        rendered_template = template.render(proxy_list=self.pacBody, default_proxy=self.default_proxy)

        with open(self.pac_file, 'w') as file:
            file.write(rendered_template)


if __name__ == "__main__":
    gfwListTxtBuilder = GfwListTxtBuilder(gfw_list_proxy={'https': 'http://192.168.8.26:8080'}, force_download=True)
    gfwListFile = gfwListTxtBuilder.build()
    print(f'gfwlist down into {gfwListFile}')

    pacFileBuilder = PacFileBuilder(pac_template='pac_template.jinja', pac_file='cicc_desktop.pac',
                                    default_proxy=bjproxy)
    pacFileBuilder.add_host("cicc.group", 'DIRECT')
    pacFileBuilder.add_host("cicc.com.cn", 'DIRECT')
    pacFileBuilder.add_host("cicconline.com", 'DIRECT')
    pacFileBuilder.add_host("cicccloud.com", 'DIRECT')
    pacFileBuilder.add_host("cicc.io", 'DIRECT')
    pacFileBuilder.add_gfw_file(f'{gfwListFile}')

    pacFileBuilder.build()
