import React, { useState } from 'react'

interface TableViewerProps {
  tables: Array<{ x: number; y: number; width: number; height: number }>
  tableData: string[][] | null
  selectedTable: number | null
  onTableSelect: (index: number) => void
}

const TableViewer: React.FC<TableViewerProps> = ({
  tables,
  tableData,
  selectedTable,
  onTableSelect
}) => {
  return (
    <div className="table-viewer">
      <div className="table-list">
        {tables.map((table, idx) => (
          <button
            key={idx}
            className={`table-item ${selectedTable === idx ? 'active' : ''}`}
            onClick={() => onTableSelect(idx)}
          >
            Table {idx + 1}
            <small>{table.width} × {table.height}px</small>
          </button>
        ))}
      </div>

      {tableData && selectedTable !== null && (
        <div className="table-data">
          <table className="extracted-table">
            <tbody>
              {tableData.map((row, rowIdx) => (
                <tr key={rowIdx}>
                  {row.map((cell, cellIdx) => (
                    <td key={cellIdx}>{cell}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

export default TableViewer
