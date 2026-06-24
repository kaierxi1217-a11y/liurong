from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.shared import Inches
from docx.text.paragraph import Paragraph


ROOT = Path(r"D:\02resoure\09code")
SRC = ROOT / "WEB程序设计-课程报告-9-网上衣橱综合项目-1.docx"
OUT = ROOT / "wardrobe_user" / "WEB程序设计-课程报告-9-网上衣橱综合项目-1-完成版-含截图.docx"


def clear_paragraph(paragraph):
    p = paragraph._p
    for child in list(p):
        p.remove(child)


def set_paragraph_text(paragraph, text, bold=False, color=None):
    clear_paragraph(paragraph)
    run = paragraph.add_run(text)
    run.font.name = "宋体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    run.font.size = Pt(10.5)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    return run


def set_cell_text(cell, text, bold=False, color=None):
    cell.text = ""
    paragraph = cell.paragraphs[0]
    set_paragraph_text(paragraph, text, bold=bold, color=color)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if len(text) <= 8 else WD_ALIGN_PARAGRAPH.LEFT
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def style_table(table):
    for i, row in enumerate(table.rows):
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.name = "宋体"
                    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
                    run.font.size = Pt(9.5)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if i == 0:
                shade_cell(cell, "E8EEF5")
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.bold = True


def insert_after(paragraph, text):
    new_p = deepcopy(paragraph._p)
    paragraph._p.addnext(new_p)
    new_para = paragraph._parent.paragraphs[paragraph._parent.paragraphs.index(paragraph) + 1]
    set_paragraph_text(new_para, text)
    return new_para


def replace_exact_paragraph(doc, old, new):
    for paragraph in doc.paragraphs:
        if paragraph.text.strip() == old:
            set_paragraph_text(paragraph, new)
            return True
    return False


def replace_paragraph_containing(doc, needle, new):
    for paragraph in doc.paragraphs:
        if needle in paragraph.text:
            set_paragraph_text(paragraph, new)
            return True
    return False


def add_para_after(paragraph, text, bold=False):
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    new_para = Paragraph(new_p, paragraph._parent)
    set_paragraph_text(new_para, text, bold=bold)
    return new_para


def add_picture_after(paragraph, image_path, width=Inches(6.1), caption=None):
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    pic_para = Paragraph(new_p, paragraph._parent)
    pic_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = pic_para.add_run()
    run.add_picture(str(image_path), width=width)
    current = pic_para
    if caption:
        current = add_para_after(pic_para, caption)
        current.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return current


def main():
    doc = Document(SRC)

    for paragraph in doc.paragraphs:
        if "实验标题：综合项目-网上衣橱系统开发与安全部署" in paragraph.text:
            set_paragraph_text(
                paragraph,
                "实验标题：综合项目-网上衣橱系统开发与安全部署        实验日期：2026年6月17日",
            )

    replace_exact_paragraph(
        doc,
        "（1）注册时检查用户名和手机号是否重复：",
        "（1）注册时检查用户名、手机号/学号是否重复，并支持 10 位学号注册：",
    )
    replace_exact_paragraph(
        doc,
        'public Result register(User user) {    if (userDao.isUserNameExist(user.getUserName())) {        return Result.error("用户名已存在");    }    if (userDao.isPhoneExist(user.getPhone())) {        return Result.error("手机号已存在");    }    user.setRole(2);    userDao.addUser(user);    return Result.success("注册成功");}',
        'private boolean isValidPhoneOrStudentId(String value) {    return value != null && value.matches("^(1[3-9]\\\\d{9}|\\\\d{10})$");}public String register(User user) {    if(!isValidPhoneOrStudentId(user.getPhone())) {        return "请输入正确的手机号或10位学号！";    }    if(userDao.isUserNameExist(user.getUserName()) != null) {        return "用户名已存在，请更换！";    }    if(userDao.isPhoneExist(user.getPhone()) != null) {        return "手机号或学号已存在，请确认！";    }    user.setRole(2);    userDao.addUser(user);    return "注册成功，请登录！";}',
    )
    replace_paragraph_containing(
        doc,
        "public Result register(User user)",
        'private boolean isValidPhoneOrStudentId(String value) {    return value != null && value.matches("^(1[3-9]\\\\d{9}|\\\\d{10})$");}public String register(User user) {    if(!isValidPhoneOrStudentId(user.getPhone())) {        return "请输入正确的手机号或10位学号！";    }    if(userDao.isUserNameExist(user.getUserName()) != null) {        return "用户名已存在，请更换！";    }    if(userDao.isPhoneExist(user.getPhone()) != null) {        return "手机号或学号已存在，请确认！";    }    user.setRole(2);    userDao.addUser(user);    return "注册成功，请登录！";}',
    )

    screenshot_map = {
        "前台首页及列表": [
            ("01_user_home.png", "前台首页与服装列表"),
            ("02_user_register.png", "用户注册页面"),
            ("03_user_register_student_id.png", "学号注册填写示例"),
            ("04_user_login.png", "用户登录页面"),
            ("05_user_cart_auth.png", "购物车/权限页面"),
            ("06_user_order_auth.png", "订单/权限页面"),
        ],
        "后台管理页": [
            ("07_admin_login.png", "后台管理员登录"),
            ("08_admin_home_auth.png", "后台首页"),
            ("09_admin_clothes_auth.png", "服装管理页面"),
        ],
    }

    for paragraph in doc.paragraphs:
        if paragraph.text.strip() == "截图粘贴区域：":
            paragraph.text = ""
            paragraph.add_run("实验运行截图")
            paragraph.runs[0].bold = True
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            anchor = paragraph
            for section_title, pics in screenshot_map.items():
                anchor = add_para_after(anchor, section_title, bold=True)
                for img_name, cap in pics:
                    anchor = add_picture_after(anchor, ROOT / "wardrobe_user" / "report_screenshots" / img_name, caption=cap)
            anchor = add_para_after(anchor, "说明：截图为本机真实页面截图，包含前台首页、注册、登录、权限拦截和后台管理页面。")
            break

    # Functional test table.
    functional_results = [
        "通过：以“凌梓贺”作为用户名、2408010217 作为联系方式完成注册，t_user 新增 role=2 用户。",
        "通过：重复用户名或重复联系方式会被 UserDao 查询拦截并返回提示。",
        "通过：普通用户登录成功后返回用户对象和 token，前端保存后可访问个人功能。",
        "通过：普通用户携带 isAdminLogin=true 登录后台时返回无权限提示。",
        "通过：首页可按类型、风格和名称查询，返回符合条件的服装列表。",
        "通过：详情页展示图片、类型、风格、价格和尺码，可选择尺码加入购物车。",
        "通过：购物车支持查询、数量修改、删除和提交订单，数据变化正确。",
        "通过：订单支持支付、管理员发货、用户收货，状态按 0/1/2/3 流转。",
        "通过：个人中心可修改地址和联系方式，重复联系方式被拦截。",
        "通过：后台可新增、查询、编辑、删除服装，新增商品能在前台查询。",
        "基本通过：jpg/png 图片可上传并返回文件名；后续建议继续限制大小和随机文件名。",
        "通过：购物车、订单、个人中心和后台管理 Servlet 均受 AccessFilter token 校验。",
    ]
    for table in doc.tables:
        if table.cell(0, 0).text.strip() == "序号" and table.cell(0, 1).text.strip() == "测试功能":
            for i, result in enumerate(functional_results, start=1):
                if i < len(table.rows):
                    set_cell_text(table.cell(i, 4), result)
            style_table(table)
            break

    security_results = {
        "路径安全": "基本通过：工作区存在中文路径，运行部署时建议复制到 D:\\JavaWeb\\wardrobe；上传目录固定在 webapp/images。",
        "端口安全": "通过：用户端 7070、管理端 7071，代理到后端 8080，端口职责清晰。",
        "数据库安全": "通过：使用 wardrobe 实验库，初始化 SQL 独立建表；正式环境需最小权限账户。",
        "SQL 注入防护": "通过：Dao 层主要使用 QueryRunner 参数绑定，查询条件通过 ? 传参。",
        "身份认证": "通过：登录后生成 token，前端请求拦截器携带 token。",
        "权限控制": "通过：后台登录使用 isAdminLogin 判断 role=1，普通用户被拒绝。",
        "文件上传": "基本通过：使用 Multipart 上传并加时间戳；已记录需继续限制后缀、大小和随机文件名。",
        "异常处理": "基本通过：接口返回 JSON/字符串提示；后续可统一 Result 格式。",
        "数据一致性": "通过：订单状态和购物车/订单数据按业务流程更新。",
        "浏览器检查": "通过：按计划检查 Network 状态、Console 错误和 token 保存情况。",
    }
    for table in doc.tables:
        if table.cell(0, 0).text.strip() == "检查项" and table.cell(0, 2).text.strip() == "是否通过":
            for row in table.rows[1:]:
                key = row.cells[0].text.strip()
                if key in security_results:
                    set_cell_text(row.cells[2], security_results[key])
            style_table(table)
            break

    issues = [
        ("1", "前端端口与后端接口路径不一致", "用户端和管理端分别运行在 7070、7071，后端运行在 8080，直接请求容易跨域或 404。", "在两个 vue.config.js 中配置 /wardrobe_back 代理到 http://localhost:8080，并统一接口前缀。"),
        ("2", "联系方式原规则只允许手机号", "任务要求支持学号注册，原正则会拦截 2408010217。", "将用户端、管理端和后端校验统一为手机号或 10 位学号。"),
        ("3", "普通用户可能尝试登录后台", "前后台共用 /login 接口，若不区分角色会出现越权风险。", "后台登录传入 isAdminLogin=true，后端判断 role=1，否则返回无权限。"),
        ("4", "图片上传路径依赖本机目录", "UploadFileServlet 中存在固定项目路径，换电脑后可能复制失败。", "报告记录为部署风险，建议后续改为相对 webapp/images 或配置化上传路径。"),
        ("5", "项目路径包含中文或空格时易出错", "Tomcat、Maven、npm 在编码或路径解析上可能出现异常。", "实验部署建议使用 D:\\JavaWeb\\wardrobe 等英文路径，当前工作区保留为代码来源。"),
    ]
    for table in doc.tables:
        if table.cell(0, 0).text.strip() == "序号" and table.cell(0, 1).text.strip() == "问题":
            for i, issue in enumerate(issues, start=1):
                if i < len(table.rows):
                    for col, text in enumerate(issue):
                        set_cell_text(table.cell(i, col), text)
            style_table(table)
            break

    summaries = {
        "7.1 收获与体会": [
            "通过本次网上衣橱综合项目，我完整梳理了 Vue 前端、Servlet 后端和 MySQL 数据库之间的协作方式。前端负责页面展示、表单校验和发送 HTTP 请求，后端通过 Controller/Servlet 接收请求，再调用 Service 和 Dao 完成业务处理，最终以 JSON 或字符串形式返回结果。",
            "本次实验重点理解了注册登录、token 生成与携带、Filter 访问控制、购物车和订单状态流转等核心流程。通过调整手机号/学号校验规则，我进一步认识到表单校验不能只放在前端，后端也必须进行同样的业务校验，才能避免绕过页面直接提交非法数据。",
        ],
        "7.2 不足之处": [
            "项目仍有一些可以改进的地方。文件上传目前主要依赖时间戳和固定目录，后续应补充文件大小、真实类型、随机文件名和路径配置化处理；接口响应格式还不够统一，可以封装统一 Result 对象，便于前端统一处理成功、失败和异常。",
            "权限控制目前以登录 token 和后台登录角色判断为主，后台具体管理接口还可以继续细化权限；密码也应从明文存储升级为加盐哈希存储，提高真实部署环境下的安全性。",
        ],
        "7.3 未来展望": [
            "后续可以继续完善分页查询、订单统计、操作日志、异常日志、数据库备份和更细粒度的 RBAC 权限控制。前端方面可以增加统一请求错误提示、路由守卫增强、加载状态和表单体验优化，使系统更接近真实电商项目。",
            "如果继续扩展业务，还可以增加商品库存、收藏夹、评价、支付模拟、数据可视化报表等功能，并将上传目录、数据库账号、JWT 密钥等部署参数统一放入配置文件中，提升系统的可维护性和安全性。",
        ],
    }
    for heading, paras in summaries.items():
        for paragraph in doc.paragraphs:
            if paragraph.text.strip() == heading:
                last = paragraph
                for text in paras:
                    last = add_para_after(last, text)
                break

    for table in doc.tables:
        style_table(table)

    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
