# -*- coding: utf-8 -*-
"""全园空间坐标：四院错落不等距，打破左右镜像；所有院墙门洞、室内、路径共用同一套坐标。"""
import math
SITES={
    # 名: 世界原点, 绕 Z 转角；局部坐标 x 向右、y 向后（南为 -y，门在南墙）
    'xiaoxiang': {'cx':-50.0, 'cy':24.5, 'rot':math.radians(-8.0)},
    'yihong':    {'cx':48.0,  'cy':17.5,  'rot':math.radians(6.0)},
    'hengwu':    {'cx':45.0,  'cy':42.0,  'rot':math.radians(-5.0)},
    'daoxiang':  {'cx':-48.0, 'cy':45.0,  'rot':math.radians(6.0)},
    'qinfang':   {'cx':-31.0, 'cy':-37.0, 'rot':math.radians(6.0)},
    'ouxiang':   {'cx':36.5,  'cy':-37.0, 'rot':math.radians(-7.0)},
}
def rot2(site,lx,ly):
    s=SITES[site]; a=s['rot']; c=math.cos(a); n=math.sin(a)
    return (lx*c - ly*n, lx*n + ly*c)
def P(site,lx,ly):
    dx,dy=rot2(site,lx,ly)
    return (SITES[site]['cx']+dx, SITES[site]['cy']+dy)
def RZ(site):
    return SITES[site]['rot']
def C(site):
    s=SITES[site]; return (s['cx'],s['cy'])
