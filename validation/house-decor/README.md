# GearLab 住宅装饰位置复查

[次卧原位置](kidsdoor-before.png) · [修复后同视角](kidsdoor.png) · [门框全景](doorway.png) · [滑开 68%](doorway-open.png) · [楼梯原位置](landing-before.png) · [楼梯调整后](landing.png)

次卧山景画原中心落在门洞边缘。画框现固定在次卧内侧实墙，距外侧门框约 48 厘米。楼梯画避开两层墙之间的楼板带和上层踢脚线。书房层板连同支架、书和花盆一起靠墙。两层镜子落在各自的洗手台后沿。电视、桌面杯筷按实际支撑面落位。窗帘杆两端以外侧挂件转接墙体，收紧靠隔墙的帘幅，流苏绳接到束带。

[房屋](../house/house.py)和[室内](../house/interiors.py)记录每组物件包含的面。[离线布局](../house/space.py)在平面扩建和家具移位后对齐接触面。网格和静态光照使用同一布局。更新了 GearLab 住宅预制体引用的 8 份室内网格和 4096² 室内图集，碰撞沿用同一网格。保留原 UV、画芯、灯光、调色、抗锯齿、描边、纹理多级采样及反射配置，未修改独立 KaedeHouse、门轨、角色或运行时代码。

[网格检查](check.py)从住宅预制体回读变换和网格。51 组物件各检查 13 × 13 个支撑点，误差阈值 0.5 毫米。另查 16 根流苏绳与束带的接点。检测 9 处门洞及两侧余量，按关门和全开位置的包围盒覆盖 18 扇直线滑动门的全行程。额外筛查未标注的室内物件，排除地表和踢脚线所在的底部 10 厘米。[结果](static.txt) · [住宅通行、站位和交互点](house.txt)

沿用住宅制作环境。执行 gear-prefabs/assets.py 的 residence()、house/gearlab/paint/bake.py、house-decor/check.py --preview 和 house/gearlab/check.py。预览为静态网格离线投射，未编译或运行 Unity，未验证实机镜头和动态碰撞。
