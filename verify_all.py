# -*- coding: utf-8 -*-
"""完整业务流程验证（curl模拟浏览器）。"""
import subprocess, sys, io, os, tempfile

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
C = r'C:\Windows\System32\curl.exe'
jar2 = os.path.join(tempfile.gettempdir(), 'c2.txt')
jar3 = os.path.join(tempfile.gettempdir(), 'c3.txt')

def get(url, jar=None, code_only=False):
    cmd = [C, '-s']
    if jar:
        cmd += ['-b', jar]
    if code_only:
        cmd += ['-o', 'NUL', '-w', '%{http_code} -> %{redirect_url}']
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.stdout

def post(url, data, jar=None, save=None, code_only=False):
    cmd = [C, '-s']
    if jar:
        cmd += ['-b', jar]
    if save:
        cmd += ['-c', save]
    if code_only:
        cmd += ['-o', 'NUL', '-w', '%{http_code} -> %{redirect_url}']
    for k, v in data:
        cmd += ['--data-urlencode', k + '=' + v]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.stdout

def pick(text, *keys):
    lines = []
    for line in text.splitlines():
        if any(k in line for k in keys):
            lines.append(line.strip())
    return lines

print('== 1. lab01 /hello（URL编码中文参数）==')
out = get('http://localhost:8080/lab01/hello?name=%E6%9B%B9%E5%8A%9F%E5%B7%A7')
print('\n'.join(pick(out, 'Hello', '服务器时间', '运行环境')))

print('\n== 2. lab02 登录（admin/123456）==')
print('登录POST =>', post('http://localhost:8080/lab02/login',
      [('username', 'admin'), ('password', '123456')], save=jar2, code_only=True))
out = get('http://localhost:8080/lab02/list', jar=jar2)
print('列表页关键行：')
print('\n'.join(pick(out, '当前用户', 'EQ-2025-00')))

print('\n== 3. lab02 新增设备 EQ-2026-100 函数信号发生器 899.00 在库 ==')
print('新增POST =>', post('http://localhost:8080/lab02/add',
      [('equipCode', 'EQ-2026-100'), ('equipName', '函数信号发生器'),
       ('price', '899.00'), ('status', '1')], jar=jar2, code_only=True))
out = get('http://localhost:8080/lab02/list', jar=jar2)
print('\n'.join(pick(out, 'EQ-2026-100')))

print('\n== 4. lab02 未登录访问/list被拦截 ==')
print('GET /list（无Cookie）=>', get('http://localhost:8080/lab02/list', code_only=True))

print('\n== 5. lab-reservation 登录（admin/123456）==')
print('登录POST =>', post('http://localhost:8080/lab-reservation/login',
      [('username', 'admin'), ('password', '123456')], save=jar3, code_only=True))
out = get('http://localhost:8080/lab-reservation/equipment/list', jar=jar3)
print('设备列表关键行：')
print('\n'.join(pick(out, 'EQ-00', '不可预约', '预约</a>')))

print('\n== 6. 业务规则①：预约开始时间早于当前时间 => 应被拒绝 ==')
out = post('http://localhost:8080/lab-reservation/reservation/add',
      [('equipId', '1'), ('beginTime', '2020-01-01T08:00'), ('endTime', '2020-01-01T10:00')],
      jar=jar3)
print('\n'.join(pick(out, '业务规则|预约开始时间不能早于当前时间')))

print('\n== 7. 业务规则②：对借出/维修中设备提交预约 => 应被拒绝 ==')
out = post('http://localhost:8080/lab-reservation/reservation/add',
      [('equipId', '2'), ('beginTime', '2027-01-01T08:00'), ('endTime', '2027-01-01T10:00')],
      jar=jar3)
print('\n'.join(pick(out, '不可预约（已借出或维修中）')))

print('\n== 8. 正常预约（未来时间）=> 应成功并出现在预约列表 ==')
print('预约POST =>', post('http://localhost:8080/lab-reservation/reservation/add',
      [('equipId', '1'), ('beginTime', '2026-12-20T09:00'), ('endTime', '2026-12-20T11:00')],
      jar=jar3, code_only=True))
out = get('http://localhost:8080/lab-reservation/reservation/list', jar=jar3)
print('预约列表关键行：')
print('\n'.join(pick(out, '预约提交成功', '示波器', '待确认')))

print('\n== 9. 业务规则③：同一设备时段重叠 => 应被拒绝 ==')
out = post('http://localhost:8080/lab-reservation/reservation/add',
      [('equipId', '1'), ('beginTime', '2026-12-20T10:00'), ('endTime', '2026-12-20T12:00')],
      jar=jar3)
print('\n'.join(pick(out, '已有预约')))

print('\n== 10. /health 健康检查 ==')
print(get('http://localhost:8080/lab-reservation/health'))

print('\n== 11. lab02 登录错误密码提示 ==')
out = post('http://localhost:8080/lab02/login', [('username', 'admin'), ('password', 'wrong')])
print('\n'.join(pick(out, '用户名或密码错误')))
