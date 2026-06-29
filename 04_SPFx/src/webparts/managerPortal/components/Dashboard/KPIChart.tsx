import * as React from 'react';
import { useEffect, useRef } from 'react';
import styles from './KPIChart.module.scss';

interface IKPIChartProps {
  type: 'bar' | 'doughnut' | 'line' | 'pie';
  data: Record<string, number>;
  title?: string;
  colors?: string[];
  formatValue?: (value: number) => string;
}

const KPIChart: React.FC<IKPIChartProps> = ({
  type,
  data,
  title,
  colors,
  formatValue
}) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    if (!canvasRef.current) return;

    const ctx = canvasRef.current.getContext('2d');
    if (!ctx) return;

    renderChart(ctx, type, data, colors, formatValue);
  }, [type, data, colors, formatValue]);

  const renderChart = (
    ctx: CanvasRenderingContext2D,
    chartType: string,
    chartData: Record<string, number>,
    chartColors?: string[],
    valuFormatter?: (value: number) => string
  ) => {
    const canvas = ctx.canvas;
    const width = canvas.width;
    const height = canvas.height;

    // Effacer le canvas
    ctx.clearRect(0, 0, width, height);

    const labels = Object.keys(chartData);
    const values = Object.values(chartData);
    const max = Math.max(...values);

    const defaultColors = [
      '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4',
      '#FFEAA7', '#DUE4E8', '#74B9FF', '#A29BFE'
    ];
    const chartColorsPalette = chartColors || defaultColors;

    if (chartType === 'bar') {
      renderBarChart(ctx, labels, values, chartColorsPalette, max, valuFormatter);
    } else if (chartType === 'doughnut') {
      renderDoughnutChart(ctx, labels, values, chartColorsPalette);
    } else if (chartType === 'line') {
      renderLineChart(ctx, labels, values, chartColorsPalette, max, valuFormatter);
    } else if (chartType === 'pie') {
      renderPieChart(ctx, labels, values, chartColorsPalette);
    }
  };

  const renderBarChart = (
    ctx: CanvasRenderingContext2D,
    labels: string[],
    values: number[],
    colors: string[],
    max: number,
    formatter?: (v: number) => string
  ) => {
    const canvas = ctx.canvas;
    const width = canvas.width;
    const height = canvas.height;
    const padding = 40;
    const chartWidth = width - 2 * padding;
    const chartHeight = height - 2 * padding;
    const barWidth = chartWidth / labels.length * 0.7;
    const gap = chartWidth / labels.length;

    // Axes
    ctx.strokeStyle = '#ddd';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(padding, padding);
    ctx.lineTo(padding, height - padding);
    ctx.lineTo(width - padding, height - padding);
    ctx.stroke();

    // Bars
    labels.forEach((label, i) => {
      const value = values[i];
      const barHeight = (value / max) * chartHeight;
      const x = padding + i * gap + (gap - barWidth) / 2;
      const y = height - padding - barHeight;

      ctx.fillStyle = colors[i % colors.length];
      ctx.fillRect(x, y, barWidth, barHeight);

      // Label
      ctx.fillStyle = '#333';
      ctx.font = '12px Arial';
      ctx.textAlign = 'center';
      ctx.fillText(label, x + barWidth / 2, height - padding + 20);

      // Value
      ctx.fillStyle = '#666';
      ctx.font = 'bold 14px Arial';
      ctx.fillText(formatter ? formatter(value) : value.toString(), x + barWidth / 2, y - 5);
    });
  };

  const renderDoughnutChart = (
    ctx: CanvasRenderingContext2D,
    labels: string[],
    values: number[],
    colors: string[]
  ) => {
    const canvas = ctx.canvas;
    const centerX = canvas.width / 2;
    const centerY = canvas.height / 2;
    const radius = Math.min(centerX, centerY) - 20;
    const innerRadius = radius * 0.6;

    const total = values.reduce((a, b) => a + b, 0);
    let currentAngle = -Math.PI / 2;

    values.forEach((value, i) => {
      const sliceAngle = (value / total) * 2 * Math.PI;

      // Draw slice
      ctx.fillStyle = colors[i % colors.length];
      ctx.beginPath();
      ctx.arc(centerX, centerY, radius, currentAngle, currentAngle + sliceAngle);
      ctx.lineTo(centerX + innerRadius * Math.cos(currentAngle + sliceAngle), centerY + innerRadius * Math.sin(currentAngle + sliceAngle));
      ctx.arc(centerX, centerY, innerRadius, currentAngle + sliceAngle, currentAngle, true);
      ctx.closePath();
      ctx.fill();

      // Draw label
      const labelAngle = currentAngle + sliceAngle / 2;
      const labelRadius = (radius + innerRadius) / 2;
      const labelX = centerX + labelRadius * Math.cos(labelAngle);
      const labelY = centerY + labelRadius * Math.sin(labelAngle);

      ctx.fillStyle = '#fff';
      ctx.font = 'bold 12px Arial';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(`${((value / total) * 100).toFixed(0)}%`, labelX, labelY);

      currentAngle += sliceAngle;
    });

    // Draw legend
    let legendY = 20;
    labels.forEach((label, i) => {
      ctx.fillStyle = colors[i % colors.length];
      ctx.fillRect(20, legendY, 15, 15);

      ctx.fillStyle = '#333';
      ctx.font = '12px Arial';
      ctx.textAlign = 'left';
      ctx.fillText(label, 40, legendY + 12);

      legendY += 25;
    });
  };

  const renderLineChart = (
    ctx: CanvasRenderingContext2D,
    labels: string[],
    values: number[],
    colors: string[],
    max: number,
    formatter?: (v: number) => string
  ) => {
    const canvas = ctx.canvas;
    const width = canvas.width;
    const height = canvas.height;
    const padding = 40;
    const chartWidth = width - 2 * padding;
    const chartHeight = height - 2 * padding;

    // Axes
    ctx.strokeStyle = '#ddd';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(padding, padding);
    ctx.lineTo(padding, height - padding);
    ctx.lineTo(width - padding, height - padding);
    ctx.stroke();

    // Line
    ctx.strokeStyle = colors[0];
    ctx.lineWidth = 2;
    ctx.beginPath();

    labels.forEach((label, i) => {
      const x = padding + (i / (labels.length - 1 || 1)) * chartWidth;
      const y = height - padding - (values[i] / max) * chartHeight;

      if (i === 0) {
        ctx.moveTo(x, y);
      } else {
        ctx.lineTo(x, y);
      }
    });

    ctx.stroke();

    // Points & labels
    labels.forEach((label, i) => {
      const x = padding + (i / (labels.length - 1 || 1)) * chartWidth;
      const y = height - padding - (values[i] / max) * chartHeight;

      ctx.fillStyle = colors[0];
      ctx.beginPath();
      ctx.arc(x, y, 4, 0, 2 * Math.PI);
      ctx.fill();

      ctx.fillStyle = '#333';
      ctx.font = '12px Arial';
      ctx.textAlign = 'center';
      ctx.fillText(label, x, height - padding + 20);
    });
  };

  const renderPieChart = (
    ctx: CanvasRenderingContext2D,
    labels: string[],
    values: number[],
    colors: string[]
  ) => {
    const canvas = ctx.canvas;
    const centerX = canvas.width / 2;
    const centerY = canvas.height / 2;
    const radius = Math.min(centerX, centerY) - 20;

    const total = values.reduce((a, b) => a + b, 0);
    let currentAngle = -Math.PI / 2;

    values.forEach((value, i) => {
      const sliceAngle = (value / total) * 2 * Math.PI;

      ctx.fillStyle = colors[i % colors.length];
      ctx.beginPath();
      ctx.arc(centerX, centerY, radius, currentAngle, currentAngle + sliceAngle);
      ctx.lineTo(centerX, centerY);
      ctx.closePath();
      ctx.fill();

      currentAngle += sliceAngle;
    });

    // Legend
    let legendY = 20;
    labels.forEach((label, i) => {
      ctx.fillStyle = colors[i % colors.length];
      ctx.fillRect(20, legendY, 15, 15);

      ctx.fillStyle = '#333';
      ctx.font = '12px Arial';
      ctx.textAlign = 'left';
      ctx.fillText(label, 40, legendY + 12);

      legendY += 25;
    });
  };

  return (
    <div className={styles.chartContainer}>
      {title && <h4 className={styles.title}>{title}</h4>}
      <canvas
        ref={canvasRef}
        width={600}
        height={300}
        className={styles.canvas}
      />
    </div>
  );
};

export default KPIChart;
