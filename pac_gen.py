import base64
import os

import requests

gfw_list_url = ''
gfw_list_proxy = {
    'http': 'http://192.168.8.26:8080',
    'https': 'http://192.168.8.26:8080'
}
cache_dir = '.cache'
bjproxy = 'bjproxy2.cicc.group:8080'
hkproxy = 'hkproxy.cicc.group:8080'


class GfwListTxtBuilder:
    gfw_list_url = None
    gfw_list_proxy = None

    def __init__(self, gfw_list_url, gfw_list_proxy, output_file):
        self.gfw_list_url = gfw_list_url
        self.gfw_list_proxy = gfw_list_proxy
        self.output_file = output_file

    def build(self):
        response = requests.get(self.gfw_list_url, proxies=self.gfw_list_proxy)
        gfw_list = base64.b64decode(response.content).decode('utf-8')

        print(os.path.exists(os.path.dirname(self.output_file)))
        with open(self.output_file, 'w') as file:
            file.write(gfw_list)
        return self.output_file


class PacFileBuilder:
    pacBody = None

    def __init__(self):
        self.pacBody = []

    def add_host(self, host, proxy):
        self.pacBody.append(f'if (shExpMatch(host, "{host}")) return "{proxy}";')

    def build(self):
        return "\n".join(self.pacBody)


class GFWList:
    gfwListContent = None

    def __init__(self, gfwFile):
        with open(f'{cache_dir}/gfwlist.txt', 'r') as file:
            self.gfwListContent = file.read().splitlines()

    def getGenerateDate(self):
        gfwListContent.split()


if __name__ == '__main__':
    gfwListTxtBuilder = GfwListTxtBuilder(
        gfw_list_url='https://raw.githubusercontent.com/gfwlist/gfwlist/master/gfwlist.txt',
        gfw_list_proxy={
            'http': 'http://192.168.8.26:8080',
            'https': 'http://192.168.8.26:8080'
        },
        output_file=f'{cache_dir}/gfwlist.txt')
    gfwListFile = gfwListTxtBuilder.build()
    gfwList = GFWList(gfwListFile)
    gfwList.


def parse_gfwlist():
    with open(f'{cache_dir}/gfwlist.txt', 'r') as file:
        gfwlist = file.read().splitlines()

    pac_rules = []

    for line in gfwlist:
        if line.startswith('||'):
            rule = line[2:]
            if '/' in rule:
                pac_rules.append('if (shExpMatch(host, "{0}")) return "DIRECT";'.format(rule))
            else:
                pac_rules.append('if (dnsDomainIs(host, "{0}")) return "DIRECT";'.format(rule))
        elif line.startswith('|'):
            rule = line[1:]
            pac_rules.append('if (shExpMatch(url, "*://{0}/*")) return "DIRECT";'.format(rule))

    return '\n'.join(pac_rules)


def generate_pac_file():
    pac_content = """
    function FindProxyForURL(url, host) \{
        // Add your proxy rules here
        // ...

        // GFWList rules
        {0}

        // Default proxy rule
        return "PROXY hkporxy.cicc.group:8080";
    \}
    """.format(parse_gfwlist())

    with open('proxy.pac', 'w') as file:
        file.write(pac_content)


generate_pac_file()
