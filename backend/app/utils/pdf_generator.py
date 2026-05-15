"""
NEXORA — PDF Generator
Invoice and receipt generation using reportlab.
"""
import io
from datetime import datetime


def generate_invoice_pdf(order_data: dict, business_data: dict) -> bytes:
    """
    Generate a PDF invoice for an order.
    Returns PDF as bytes.
    
    Falls back to a simple text-based PDF if reportlab is not installed.
    """
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2*cm, bottomMargin=2*cm)
        elements = []
        styles = getSampleStyleSheet()

        # Title
        title_style = ParagraphStyle('Title', parent=styles['Title'], fontSize=24, textColor=colors.HexColor('#6C5CE7'))
        elements.append(Paragraph(business_data.get('name', 'NEXORA'), title_style))
        elements.append(Spacer(1, 12))

        # Business info
        info_style = ParagraphStyle('Info', parent=styles['Normal'], fontSize=10, textColor=colors.grey)
        elements.append(Paragraph(f"Adres: {business_data.get('address', '-')}", info_style))
        elements.append(Paragraph(f"Tel: {business_data.get('phone', '-')}", info_style))
        elements.append(Paragraph(f"Fatura Tarihi: {datetime.now().strftime('%d/%m/%Y %H:%M')}", info_style))
        elements.append(Paragraph(f"Fatura No: #{order_data.get('id', '0000')}", info_style))
        elements.append(Spacer(1, 24))

        # Items table
        table_data = [['#', 'Ürün/Hizmet', 'Adet', 'Birim Fiyat', 'Toplam']]
        items = order_data.get('items', [])
        for i, item in enumerate(items, 1):
            qty = item.get('quantity', 1)
            price = item.get('price', 0)
            table_data.append([
                str(i),
                item.get('name', '-'),
                str(qty),
                f"{price:.2f} ₺",
                f"{qty * price:.2f} ₺"
            ])

        table = Table(table_data, colWidths=[1.5*cm, 8*cm, 2*cm, 3*cm, 3*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6C5CE7')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F8F9FA')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#DEE2E6')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8F9FA')]),
        ]))
        elements.append(table)
        elements.append(Spacer(1, 24))

        # Totals
        total_style = ParagraphStyle('Total', parent=styles['Normal'], fontSize=14, alignment=2)
        elements.append(Paragraph(f"Ara Toplam: {order_data.get('subtotal', 0):.2f} ₺", total_style))
        elements.append(Paragraph(f"KDV: {order_data.get('tax', 0):.2f} ₺", total_style))

        grand_total_style = ParagraphStyle('GrandTotal', parent=styles['Normal'], fontSize=18, alignment=2, textColor=colors.HexColor('#6C5CE7'))
        elements.append(Paragraph(f"Genel Toplam: {order_data.get('total', 0):.2f} ₺", grand_total_style))

        # Footer
        elements.append(Spacer(1, 48))
        footer_style = ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.grey, alignment=1)
        elements.append(Paragraph("Bu fatura NEXORA Otomasyon Sistemi tarafından oluşturulmuştur.", footer_style))

        doc.build(elements)
        return buffer.getvalue()

    except ImportError:
        # Fallback: return a simple text receipt
        lines = [
            f"===== {business_data.get('name', 'NEXORA')} =====",
            f"Fatura No: #{order_data.get('id', '0000')}",
            f"Tarih: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
            "",
        ]
        for item in order_data.get('items', []):
            lines.append(f"  {item.get('name', '-')} x{item.get('quantity', 1)} = {item.get('price', 0):.2f} ₺")
        lines.append("")
        lines.append(f"Toplam: {order_data.get('total', 0):.2f} ₺")
        return "\n".join(lines).encode('utf-8')
