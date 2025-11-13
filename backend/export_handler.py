"""
Export Handler
Exports extracted content to Excel (.xlsx) or Word (.docx) formats
"""

import logging
from pathlib import Path
from typing import List, Dict, Any

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

logger = logging.getLogger(__name__)


class ExportHandler:
    """
    Handles exporting extracted data to Excel and Word formats
    """
    
    def export(
        self,
        format_type: str,
        filename: str,
        content: str,
        tables: List[Dict[str, Any]],
        output_dir: Path
    ) -> str:
        """
        Export content to specified format
        
        Args:
            format_type: 'excel' or 'word'
            filename: Output filename (without extension)
            content: Extracted text content
            tables: List of detected tables
            output_dir: Directory to save file
        
        Returns:
            Path to generated file
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        if format_type == 'excel':
            return self._export_to_excel(filename, content, tables, output_dir)
        elif format_type == 'word':
            return self._export_to_word(filename, content, tables, output_dir)
        else:
            raise ValueError(f"Unsupported format: {format_type}")
    
    def _export_to_excel(
        self,
        filename: str,
        content: str,
        tables: List[Dict[str, Any]],
        output_dir: Path
    ) -> str:
        """
        Export to Excel format
        
        Args:
            filename: Output filename
            content: Text content
            tables: Tables data
            output_dir: Output directory
        
        Returns:
            Path to Excel file
        """
        try:
            output_path = output_dir / f"{filename}.xlsx"
            
            # Create workbook
            wb = Workbook()
            
            # Add extracted text sheet
            if content.strip():
                ws_text = wb.active
                ws_text.title = "Extracted Text"
                ws_text['A1'] = "Extracted Content"
                ws_text['A1'].font = Font(bold=True, size=12)
                ws_text['A2'] = content
                ws_text['A2'].alignment = Alignment(wrap_text=True, vertical='top')
                ws_text.column_dimensions['A'].width = 80
                ws_text.row_dimensions[2].height = 200
            else:
                ws_text = None
            
            # Add tables sheets
            for i, table in enumerate(tables):
                ws = wb.create_sheet(f"Table_{i+1}")
                self._populate_excel_sheet(ws, table['data'])
            
            # Remove empty default sheet if we added tables
            if len(tables) > 0 and ws_text is None:
                if "Sheet" in wb.sheetnames:
                    del wb["Sheet"]
            
            wb.save(output_path)
            logger.info(f"Excel file created: {output_path}")
            
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error exporting to Excel: {str(e)}", exc_info=True)
            raise
    
    def _populate_excel_sheet(self, ws, table_data: List[List[str]]):
        """
        Populate Excel worksheet with table data
        
        Args:
            ws: Openpyxl worksheet
            table_data: 2D list of cell values
        """
        # Style definitions
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Write data
        for row_idx, row in enumerate(table_data, 1):
            for col_idx, cell_value in enumerate(row, 1):
                cell = ws.cell(row=row_idx, column=col_idx)
                cell.value = cell_value
                cell.alignment = Alignment(wrap_text=True, vertical='top')
                cell.border = border
                
                # Style header row
                if row_idx == 1:
                    cell.fill = header_fill
                    cell.font = header_font
        
        # Adjust column widths
        for col_idx in range(1, len(table_data[0]) + 1 if table_data else 1):
            ws.column_dimensions[chr(64 + col_idx)].width = 20
    
    def _export_to_word(
        self,
        filename: str,
        content: str,
        tables: List[Dict[str, Any]],
        output_dir: Path
    ) -> str:
        """
        Export to Word format
        
        Args:
            filename: Output filename
            content: Text content
            tables: Tables data
            output_dir: Output directory
        
        Returns:
            Path to Word file
        """
        try:
            output_path = output_dir / f"{filename}.docx"
            
            # Create document
            doc = Document()
            
            # Add title
            title = doc.add_heading(f"Extracted Content - {filename}", 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # Add extracted text
            if content.strip():
                doc.add_heading("Text Content", level=1)
                p = doc.add_paragraph(content)
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            
            # Add tables
            if tables:
                doc.add_heading("Detected Tables", level=1)
                
                for i, table in enumerate(tables):
                    doc.add_heading(f"Table {i+1}", level=2)
                    self._add_table_to_word(doc, table['data'])
                    doc.add_paragraph()  # Spacing
            
            doc.save(output_path)
            logger.info(f"Word file created: {output_path}")
            
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error exporting to Word: {str(e)}", exc_info=True)
            raise
    
    def _add_table_to_word(self, doc: Document, table_data: List[List[str]]):
        """
        Add table to Word document
        
        Args:
            doc: python-docx Document
            table_data: 2D list of cell values
        """
        if not table_data:
            return
        
        # Create table
        rows = len(table_data)
        cols = len(table_data[0]) if table_data else 1
        table = doc.add_table(rows=rows, cols=cols)
        table.style = 'Light Grid Accent 1'
        
        # Populate cells
        for row_idx, row in enumerate(table_data):
            for col_idx, cell_value in enumerate(row):
                cell = table.rows[row_idx].cells[col_idx]
                cell.text = str(cell_value)
                
                # Style header row
                if row_idx == 0:
                    for paragraph in cell.paragraphs:
                        for run in paragraph.runs:
                            run.font.bold = True
