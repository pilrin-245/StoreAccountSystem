# JavaEE8 实验环境使用说明

本目录包含 8 个实验对应的 3 个 JavaEE8（javax.*）+ Tomcat9 + MySQL8 项目，以及在本机一键运行的全部环境（Maven 3.9.16、MySQL 8.0.37、Tomcat 9.0.124 均为便携版，位于 `tools\`）。

## 一、访问地址（当前已启动，浏览器直接打开）

| 应用 | 地址 | 说明 |
|---|---|---|
| 实验一 HelloServlet | http://localhost:8080/lab01/hello?name=曹功巧 | 生命周期日志、可选参数name、UTF-8输出 |
| 实验一 手动部署地址（报告插图） | http://localhost:8080/lab01-servlet-basic/hello | 同一个应用的第二份WAR，上下文路径默认为WAR文件名，内容完全一致 |
| 实验二/三 设备管理 | http://localhost:8080/lab02/login.jsp | 登录 admin / 123456 |
| 实验四~八 设备预约系统 | http://localhost:8080/lab-reservation/login | 登录 admin / 123456 |
| 健康检查 | http://localhost:8080/lab-reservation/health | 返回 {"app":"lab-reservation","version":"1.1","db":"UP"} |

实验一报告插图中「修复前 /hello 返回 404（映射路径误写为 /helo）」是报告里描述的**已修复的历史问题**，用于对比讲解，真实系统始终保持 `/hello` 可访问（HTTP 200），不需要复现 404。报告中「修复后 urlPatterns 改回 /hello」对应的就是上表 `/lab01/hello`。

预约系统业务规则（实验五要求的三条真实规则）：
1. 预约开始时间不能早于当前时间（提交过去时间会被拒绝）；
2. 设备状态为"借出/维修中"时不可预约（EQ-002、EQ-003 即为不可预约状态）；
3. 同一设备与已有预约时段重叠时不可重复预约（先成功预约一次，再用重叠时段提交即被拒绝）。

## 二、启动 / 停止

```
scripts\1-start-mysql.bat       启动MySQL（端口3308，root密码为空）
scripts\2-start-tomcat.bat      启动Tomcat 9（端口8080，部署lab01/lab02/lab-reservation）
```

停止：Tomcat 运行 `tools\apache-tomcat-9.0.124\bin\shutdown.bat`（或直接关闭其窗口）；MySQL 直接关闭其控制台窗口。

## 三、常用维护脚本

```
scripts\3-rebuild-databases.bat   重建 lab02 / lab_reservation 两个数据库（含测试数据与admin账号）
scripts\4-rebuild-deploy.bat      Maven重新构建3个项目并部署WAR到Tomcat（改代码后执行，再重启Tomcat）
```

## 四、环境信息

| 组件 | 位置 | 说明 |
|---|---|---|
| JDK | C:\Program Files\Java\jdk-21.0.12.1 | 本机已有，Maven按release 11编译 |
| Maven 3.9.16 | tools\apache-maven-3.9.16 | 便携版 |
| MySQL 8.0.37 | tools\mysql-8.0.37-winx64 | 便携版，端口3308（本机3306/3307已被其他MySQL实例占用），数据目录 mysql\data，配置 mysql\my.ini |
| Tomcat 9.0.124 | tools\apache-tomcat-9.0.124 | 便携版，端口8080，javax.servlet 4.0 |

注意：本机原有其他 MySQL 服务占用了 3306/3307 端口，本实验环境使用 **3308** 端口，请勿改动 `mysql\my.ini` 与各项目 `db.properties` 中的端口。

## 五、项目源码结构

```
projects\
 ├─ lab01-servlet-basic\     实验一：HelloServlet（@WebServlet /hello、生命周期日志）
 ├─ lab02-labmvc\            实验二/三：设备管理
 │   └─ src\main\java\com\example\lab02
 │        ├─ web\      LoginServlet / LogoutServlet / EquipmentListServlet / EquipmentAddServlet（PRG）
 │        ├─ filter\   EncodingFilter（/*） / LoginCheckFilter（/list、/add）
 │        ├─ service\  EquipmentService（业务校验） / BusinessException
 │        ├─ dao\      EquipmentDao / DBUtil（db.properties外置）
 │        └─ entity\   Equipment
 │   └─ src\main\webapp\  login.jsp / list.jsp（JSTL+EL）/ add.jsp / error.jsp
 └─ lab-reservation\         实验四~八：实验室设备预约系统
     └─ src\main\java\com\example\labreservation
          ├─ web\     Login/Logout/EquipmentList/ReservationAdd/ReservationList/HealthServlet
          ├─ filter\  EncodingFilter / LoginCheckFilter（/equipment/*、/reservation/*）
          ├─ service\ ReservationService（三条业务规则）
          ├─ dao\     EquipmentDao / ReservationDao（时段重叠校验）/ DBUtil
          └─ entity\  Equipment / Reservation
     └─ src\main\webapp\  login.jsp / list.jsp / reservationForm.jsp / reservationList.jsp / error.jsp

sql\                    数据库初始化脚本（lab02_init.sql、lab_reservation_init.sql）
scripts\                启动/维护脚本
```

所有 import 均为 `javax.*`（JavaEE8），无任何 jakarta.* / Tomcat10+ 依赖，符合课程技术基线。

## 六、已通过的运行验证

- 实验一：/hello 输出问候与服务器时间，中文无乱码；
- 实验二：登录→列表→新增（EQ-2026-100）→列表可见→数据库可查；未登录访问/list被Filter拦截跳转登录页；错误密码提示"用户名或密码错误"；
- 实验三：JSTL/EL列表渲染、注销后再次访问被拦截；
- 实验五：规则①（过去时间被拒）、规则②（借出/维修设备被拒）、规则③（时段重叠被拒）、正常预约成功出现在列表；
- 实验七：/health 返回 db:UP（停掉MySQL后返回 db:DOWN）。
