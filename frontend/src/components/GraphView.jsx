import React, { useRef, useEffect } from 'react';
import * as d3 from 'd3';

export default function GraphView({ data }) {
  const svgRef = useRef(null);
  const containerRef = useRef(null);

  useEffect(() => {
    if (!data || !data.nodes || data.nodes.length === 0) return;

    const container = containerRef.current;
    const width = container.clientWidth;
    const height = 350;

    // Clear previous
    d3.select(svgRef.current).selectAll('*').remove();

    const svg = d3.select(svgRef.current)
      .attr('width', width)
      .attr('height', height);

    // Create simulation
    const simulation = d3.forceSimulation(data.nodes)
      .force('link', d3.forceLink(data.edges).id(d => d.id).distance(60))
      .force('charge', d3.forceManyBody().strength(-120))
      .force('center', d3.forceCenter(width / 2, height / 2))
      .force('collision', d3.forceCollide().radius(20));

    // Links
    const link = svg.append('g')
      .selectAll('line')
      .data(data.edges)
      .join('line')
      .attr('stroke', d => {
        const sourceNode = data.nodes.find(n => n.id === (typeof d.source === 'object' ? d.source.id : d.source));
        const targetNode = data.nodes.find(n => n.id === (typeof d.target === 'object' ? d.target.id : d.target));
        if ((sourceNode?.flagged) || (targetNode?.flagged)) return '#ff4757';
        return 'rgba(255,255,255,0.15)';
      })
      .attr('stroke-width', d => Math.min(3, Math.max(0.5, (d.count || 1) * 0.5)));

    // Nodes
    const node = svg.append('g')
      .selectAll('circle')
      .data(data.nodes)
      .join('circle')
      .attr('r', d => {
        const base = 4 + Math.min(8, (d.degree || 1) * 0.5);
        return d.flagged ? base + 2 : base;
      })
      .attr('fill', d => {
        if (d.flagged) return '#ff4757';
        const c = d.centrality || 0;
        if (c > 0.05) return '#ffa502';
        return '#00BAF2';
      })
      .attr('stroke', d => d.flagged ? '#ff6b6b' : 'rgba(255,255,255,0.3)')
      .attr('stroke-width', d => d.flagged ? 2.5 : 1)
      .style('cursor', 'pointer');

    // Glow for flagged nodes
    node.filter(d => d.flagged)
      .attr('filter', 'url(#glow)');

    // Add glow filter
    const defs = svg.append('defs');
    const filter = defs.append('filter').attr('id', 'glow');
    filter.append('feGaussianBlur').attr('stdDeviation', '3').attr('result', 'coloredBlur');
    const feMerge = filter.append('feMerge');
    feMerge.append('feMergeNode').attr('in', 'coloredBlur');
    feMerge.append('feMergeNode').attr('in', 'SourceGraphic');

    // Labels for flagged nodes
    const labels = svg.append('g')
      .selectAll('text')
      .data(data.nodes.filter(n => n.flagged || (n.degree || 0) > 5))
      .join('text')
      .text(d => d.id)
      .attr('font-size', '8px')
      .attr('fill', d => d.flagged ? '#ff6b6b' : 'rgba(255,255,255,0.6)')
      .attr('font-family', 'Inter, sans-serif')
      .attr('font-weight', d => d.flagged ? '700' : '400')
      .attr('text-anchor', 'middle')
      .attr('dy', -12);

    // Tooltip
    node.append('title')
      .text(d => `${d.id}\nDegree: ${d.degree}\nCentrality: ${(d.centrality || 0).toFixed(4)}${d.flagged ? '\n⚠️ FLAGGED' : ''}`);

    // Tick
    simulation.on('tick', () => {
      link
        .attr('x1', d => d.source.x)
        .attr('y1', d => d.source.y)
        .attr('x2', d => d.target.x)
        .attr('y2', d => d.target.y);

      node
        .attr('cx', d => Math.max(10, Math.min(width - 10, d.x)))
        .attr('cy', d => Math.max(10, Math.min(height - 10, d.y)));

      labels
        .attr('x', d => d.x)
        .attr('y', d => d.y);
    });

    // Drag
    node.call(d3.drag()
      .on('start', (event, d) => {
        if (!event.active) simulation.alphaTarget(0.3).restart();
        d.fx = d.x;
        d.fy = d.y;
      })
      .on('drag', (event, d) => {
        d.fx = event.x;
        d.fy = event.y;
      })
      .on('end', (event, d) => {
        if (!event.active) simulation.alphaTarget(0);
        d.fx = null;
        d.fy = null;
      })
    );

    // Legend
    const legend = svg.append('g').attr('transform', `translate(${width - 140}, 20)`);
    
    const legendItems = [
      { color: '#00BAF2', label: 'Normal Node' },
      { color: '#ffa502', label: 'High Activity' },
      { color: '#ff4757', label: 'Flagged Node' },
    ];

    legendItems.forEach((item, i) => {
      legend.append('circle')
        .attr('cx', 6).attr('cy', i * 18)
        .attr('r', 5).attr('fill', item.color);
      legend.append('text')
        .attr('x', 16).attr('y', i * 18 + 4)
        .text(item.label)
        .attr('font-size', '10px')
        .attr('fill', 'rgba(255,255,255,0.7)')
        .attr('font-family', 'Inter, sans-serif');
    });

    return () => simulation.stop();
  }, [data]);

  return (
    <div ref={containerRef} className="graph-container">
      {(!data || !data.nodes || data.nodes.length === 0) ? (
        <div style={{
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          height: '100%', color: 'rgba(255,255,255,0.4)', fontSize: '0.85rem',
        }}>
          Trigger scenarios to populate the graph
        </div>
      ) : (
        <svg ref={svgRef} />
      )}
    </div>
  );
}
