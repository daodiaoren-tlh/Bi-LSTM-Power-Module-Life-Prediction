from fpdf import FPDF
import matplotlib.pyplot as plt
import numpy as np
from PyPDF2 import PdfFileWriter, PdfFileReader
from reportlab.pdfgen import canvas
import io
import pandas as pd
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from jinja2 import Environment, FileSystemLoader
import hashlib

class ReportGenerator:
    @staticmethod
    def generate_pdf_report(self, prediction_data, filename="report.pdf"):
        """添加书签和目录的报告"""
        pdf = FPDF()
        pdf.add_page()
        
        # 添加书签
        pdf.bookmark('摘要', level=0)
        pdf.bookmark('详细分析', level=0)
        
        # 添加目录
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, '目录', 0, 1)
        pdf.set_font('Arial', '', 12)
        pdf.cell(0, 10, '1. 摘要', ln=1)
        pdf.cell(0, 10, '2. 详细分析', ln=1)
        
        pdf.set_font("Arial", size=12)
        
        # 添加多语言标题
        pdf.cell(200, 10, txt=translations[lang]['title'], ln=1, align='C')
        
        # 添加预测结果
        pdf.cell(200, 10, 
                txt=f"{translations[lang]['rul']}: {prediction_data['rul']}小时", 
                ln=1)
        
        # 添加建议
        pdf.multi_cell(0, 10, txt="建议: " + prediction_data['recommendation'])
        
        # 保存文件
        pdf.output(filename)
    
    @staticmethod
    def _add_trend_chart(pdf, history_data):
        """添加历史趋势图表"""
        plt.figure(figsize=(8, 4))
        plt.plot(history_data['date'], history_data['rul'], label='剩余寿命')
        plt.title('剩余寿命历史趋势')
        plt.legend()
        
        chart_path = 'temp_chart.png'
        plt.savefig(chart_path)
        pdf.image(chart_path, x=10, y=pdf.get_y(), w=180)
        pdf.ln(60)  # 移动位置到图表下方
        os.remove(chart_path)
    
    @staticmethod
    def _add_analysis_section(pdf, analysis_data):
        """添加详细分析章节"""
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(200, 10, txt='详细分析', ln=1)
        pdf.set_font('Arial', '', 12)
        
        # 添加影响因素分析
        pdf.multi_cell(0, 10, txt="主要影响因素:")
        for factor in analysis_data['factors']:
            pdf.cell(0, 10, txt=f"- {factor['name']}: 影响度{factor['impact']}%", ln=1)
        
        # 添加建议
        pdf.ln(5)
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, txt='维护建议:', ln=1)
        pdf.set_font('Arial', '', 12)
        pdf.multi_cell(0, 10, txt=analysis_data['recommendation'])
    
    @staticmethod
    def _add_company_header(pdf, logo_path='company_logo.png'):
        """添加企业标识页眉"""
        pdf.image(logo_path, x=10, y=8, w=30)
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, '企业名称', 0, 1, 'R')
        pdf.set_font('Arial', '', 12)
        pdf.cell(0, 10, '功率模块健康监测系统', 0, 1, 'R')
        pdf.ln(20)
    
    @staticmethod
    def add_interactive_elements(pdf_path):
        """添加交互式元素到PDF报告"""
        packet = io.BytesIO()
        can = canvas.Canvas(packet)
        
        # 添加交互式按钮
        can.drawString(100, 100, "点击查看详细分析:")
        can.linkURL("#detailed_analysis", (100, 100, 200, 120))
        
        # 保存交互层
        can.save()
        packet.seek(0)
        new_pdf = PdfFileReader(packet)
        
        # 合并到原PDF
        existing_pdf = PdfFileReader(open(pdf_path, "rb"))
        output = PdfFileWriter()
        
        page = existing_pdf.getPage(0)
        page.mergePage(new_pdf.getPage(0))
        output.addPage(page)
        
        # 保存新PDF
        with open("interactive_" + pdf_path, "wb") as f:
            output.write(f)

    @staticmethod
    def export_to_excel(prediction_data, filename="report.xlsx"):
        """导出数据到Excel"""
        df = pd.DataFrame({
            '预测日期': [pd.Timestamp.now()],
            '剩余寿命(小时)': [prediction_data['rul']],
            '置信度': [prediction_data.get('confidence', 0.95)]
        })
        
        # 添加详细数据
        if 'raw_data' in prediction_data:
            df_details = pd.DataFrame(prediction_data['raw_data'])
            
            with pd.ExcelWriter(filename) as writer:
                df.to_excel(writer, sheet_name='摘要', index=False)
                df_details.to_excel(writer, sheet_name='详细数据', index=False)

    @staticmethod
    def send_by_email(report_path, recipient, subject="功率模块寿命预测报告"):
        """自动发送报告邮件"""
        msg = MIMEMultipart()
        msg['From'] = 'noreply@yourcompany.com'
        msg['To'] = recipient
        msg['Subject'] = subject
        
        # 添加报告附件
        with open(report_path, 'rb') as f:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header('Content-Disposition',
                          f'attachment; filename={report_path}')
            msg.attach(part)
        
        # 发送邮件
        with smtplib.SMTP('smtp.yourcompany.com', 587) as server:
            server.starttls()
            server.login('user', 'password')
            server.send_message(msg)

    def generate_from_template(self, template_name, data, output_file):
        """使用模板生成报告"""
        env = Environment(loader=FileSystemLoader('templates'))
        template = env.get_template(template_name)
        
        # 渲染HTML
        html = template.render(data)
        
        # 转换为PDF
        pdfkit.from_string(html, output_file)

    @staticmethod
    def version_report(report_path, version_notes=''):
        """版本化报告文件"""
        # 计算文件哈希
        with open(report_path, 'rb') as f:
            file_hash = hashlib.md5(f.read()).hexdigest()
        
        # 创建版本目录
        version_dir = f'report_versions/{file_hash}'
        os.makedirs(version_dir, exist_ok=True)
        
        # 保存报告和版本信息
        version_file = os.path.join(version_dir, os.path.basename(report_path))
        shutil.copy(report_path, version_file)
        
        with open(os.path.join(version_dir, 'version_info.txt'), 'w') as f:
            f.write(f"版本哈希: {file_hash}\n")
            f.write(f"创建时间: {pd.Timestamp.now()}\n")
            f.write(f"版本说明: {version_notes}\n")