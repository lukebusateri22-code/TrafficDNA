import jsPDF from 'jspdf';
import 'jspdf-autotable';

export const exportToPDF = (results, attackStats) => {
  const doc = new jsPDF();
  
  // Title
  doc.setFontSize(20);
  doc.setTextColor(59, 130, 246); // Blue
  doc.text('TrafficDNA Analysis Report', 14, 20);
  
  // Subtitle
  doc.setFontSize(10);
  doc.setTextColor(107, 114, 128); // Gray
  doc.text(`Generated: ${new Date().toLocaleString()}`, 14, 28);
  
  // Summary Section
  doc.setFontSize(14);
  doc.setTextColor(31, 41, 55); // Dark gray
  doc.text('Executive Summary', 14, 40);
  
  doc.setFontSize(10);
  const totalSamples = results.length;
  const anomalies = results.filter(r => r.is_anomaly).length;
  const normal = totalSamples - anomalies;
  const anomalyRate = ((anomalies / totalSamples) * 100).toFixed(1);
  
  doc.text(`Total Samples Analyzed: ${totalSamples}`, 14, 50);
  doc.text(`Anomalies Detected: ${anomalies} (${anomalyRate}%)`, 14, 56);
  doc.text(`Normal Traffic: ${normal} (${(100 - anomalyRate).toFixed(1)}%)`, 14, 62);
  
  // Attack Statistics
  let yPos = 75;
  if (attackStats && attackStats.attack_breakdown) {
    doc.setFontSize(14);
    doc.text('Attack Type Breakdown', 14, yPos);
    
    yPos = 85;
    doc.setFontSize(10);
    
    Object.entries(attackStats.attack_breakdown).forEach(([type, data]) => {
      if (data.count > 0) {
        doc.text(`${type}: ${data.count} (${data.percentage.toFixed(1)}%)`, 20, yPos);
        yPos += 6;
      }
    });
    
    yPos += 10;
  }
  
  // Severity Breakdown
  if (attackStats && attackStats.severity_breakdown) {
    doc.setFontSize(14);
    doc.text('Severity Levels', 14, yPos);
    yPos += 10;
    
    doc.setFontSize(10);
    const severity = attackStats.severity_breakdown;
    doc.setTextColor(220, 38, 38); // Red
    doc.text(`High: ${severity.high || 0}`, 20, yPos);
    yPos += 6;
    doc.setTextColor(251, 146, 60); // Orange
    doc.text(`Medium: ${severity.medium || 0}`, 20, yPos);
    yPos += 6;
    doc.setTextColor(34, 197, 94); // Green
    doc.text(`Low: ${severity.low || 0}`, 20, yPos);
    yPos += 10;
  }
  
  // Detailed Results Table
  doc.addPage();
  doc.setFontSize(14);
  doc.setTextColor(31, 41, 55);
  doc.text('Detailed Analysis Results', 14, 20);
  
  // Prepare table data
  const tableData = results.slice(0, 50).map(r => [
    r.sample_index,
    r.is_anomaly ? 'Anomaly' : 'Normal',
    (r.anomaly_score * 100).toFixed(1) + '%',
    r.attack_classification?.attack_type || 'N/A',
    r.attack_classification?.severity || 'N/A'
  ]);
  
  doc.autoTable({
    startY: 30,
    head: [['Sample', 'Status', 'Score', 'Attack Type', 'Severity']],
    body: tableData,
    theme: 'striped',
    headStyles: {
      fillColor: [59, 130, 246],
      textColor: 255,
      fontStyle: 'bold'
    },
    alternateRowStyles: {
      fillColor: [249, 250, 251]
    },
    styles: {
      fontSize: 8,
      cellPadding: 3
    },
    columnStyles: {
      0: { cellWidth: 20 },
      1: { cellWidth: 30 },
      2: { cellWidth: 25 },
      3: { cellWidth: 40 },
      4: { cellWidth: 25 }
    }
  });
  
  // Model Information
  const finalY = doc.lastAutoTable.finalY || 30;
  if (finalY < 250) {
    doc.setFontSize(12);
    doc.text('Model Information', 14, finalY + 15);
    doc.setFontSize(9);
    doc.text('Ensemble Method: Autoencoder + Isolation Forest + DBSCAN', 14, finalY + 22);
    doc.text('Weights: Autoencoder (0.4), Isolation Forest (0.35), DBSCAN (0.25)', 14, finalY + 28);
  }
  
  // Footer
  const pageCount = doc.internal.getNumberOfPages();
  for (let i = 1; i <= pageCount; i++) {
    doc.setPage(i);
    doc.setFontSize(8);
    doc.setTextColor(156, 163, 175);
    doc.text(
      `TrafficDNA - Page ${i} of ${pageCount}`,
      doc.internal.pageSize.getWidth() / 2,
      doc.internal.pageSize.getHeight() - 10,
      { align: 'center' }
    );
  }
  
  // Save the PDF
  doc.save(`TrafficDNA_Report_${new Date().toISOString().split('T')[0]}.pdf`);
};
