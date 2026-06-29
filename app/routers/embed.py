"""
CoherenceGraph — Embeddable Widget Router
GET /embed.js — JavaScript widget for embedding on any site
"""
from fastapi import APIRouter, Response

router = APIRouter()


@router.get("/embed.js", summary="Embeddable CoherenceGraph widget", include_in_schema=False)
async def embed_widget():
    """
    Returns a self-contained JavaScript widget that can be embedded on any website.
    Usage: <script src="https://coherence.innerinetcompany.com/embed.js"></script>
    """
    js_code = """
(function() {
    'use strict';
    
    const API_BASE = 'https://coherence.innerinetcompany.com/v1';
    
    // Create container
    const container = document.createElement('div');
    container.id = 'coherencegraph-widget';
    container.innerHTML = `
        <div style="font-family: system-ui, sans-serif; max-width: 500px; margin: 20px auto; padding: 24px; border: 1px solid #e0e0e0; border-radius: 12px; background: #fff;">
            <div style="text-align: center; margin-bottom: 16px;">
                <h3 style="margin: 0; font-size: 18px;">🧠 CoherenceGraph</h3>
                <p style="margin: 4px 0 0; font-size: 12px; color: #666;">Check your AI's coherence</p>
            </div>
            <textarea id="cg-prompt" placeholder="Paste the original prompt..." style="width: 100%; height: 60px; padding: 8px; border: 1px solid #ccc; border-radius: 6px; font-size: 13px; resize: vertical; box-sizing: border-box;"></textarea>
            <textarea id="cg-output" placeholder="Paste the AI output..." style="width: 100%; height: 120px; padding: 8px; border: 1px solid #ccc; border-radius: 6px; font-size: 13px; resize: vertical; margin-top: 8px; box-sizing: border-box;"></textarea>
            <button id="cg-score-btn" style="width: 100%; padding: 10px; margin-top: 12px; background: #6c5ce7; color: white; border: none; border-radius: 6px; font-size: 14px; cursor: pointer; font-weight: 600;">
                Score Coherence (Free)
            </button>
            <div id="cg-result" style="margin-top: 16px; display: none;"></div>
            <p style="text-align: center; font-size: 11px; color: #999; margin-top: 12px;">
                Powered by <a href="https://coherence.innerinetcompany.com" target="_blank" style="color: #6c5ce7;">CoherenceGraph</a> · Free 3/hour
            </p>
        </div>
    `;
    
    // Insert into page
    const scriptTag = document.currentScript;
    if (scriptTag && scriptTag.parentNode) {
        scriptTag.parentNode.insertBefore(container, scriptTag.nextSibling);
    } else {
        document.body.appendChild(container);
    }
    
    // Add styles
    const style = document.createElement('style');
    style.textContent = `
        #coherencegraph-widget * { box-sizing: border-box; }
        #coherencegraph-widget button:hover { opacity: 0.9; }
        #coherencegraph-widget button:disabled { opacity: 0.6; cursor: not-allowed; }
        .cg-score-badge { display: inline-block; padding: 4px 12px; border-radius: 20px; font-weight: bold; font-size: 14px; }
        .cg-grade-ap, .cg-grade-a { background: #00ff88; color: #003322; }
        .cg-grade-bp, .cg-grade-b { background: #ccaa22; color: #fff; }
        .cg-grade-c { background: #dd8800; color: #fff; }
        .cg-grade-d, .cg-grade-f { background: #ff4444; color: #fff; }
        .cg-dimension-row { display: flex; justify-content: space-between; padding: 4px 0; font-size: 12px; }
        .cg-dimension-bar { height: 4px; background: #e0e0e0; border-radius: 2px; margin-top: 2px; }
        .cg-dimension-fill { height: 100%; border-radius: 2px; transition: width 0.3s; }
    `;
    document.head.appendChild(style);
    
    // Event listeners
    document.getElementById('cg-score-btn').addEventListener('click', async function() {
        const prompt = document.getElementById('cg-prompt').value.trim();
        const output = document.getElementById('cg-output').value.trim();
        const btn = this;
        const resultDiv = document.getElementById('cg-result');
        
        if (prompt.length < 10) { alert('Please enter at least 10 characters in the prompt'); return; }
        if (output.length < 20) { alert('Please enter at least 20 characters in the output'); return; }
        
        btn.disabled = true;
        btn.textContent = 'Scoring...';
        resultDiv.style.display = 'none';
        
        try {
            const resp = await fetch(API_BASE + '/score', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ prompt, output, content_type: 'general', source: 'embed' }),
            });
            
            const data = await resp.json();
            
            if (resp.status === 429) {
                resultDiv.innerHTML = '<p style="color: #ff4444; font-size: 13px;">Rate limit exceeded. Try again in an hour or get an API key.</p>';
                resultDiv.style.display = 'block';
                return;
            }
            
            const gradeClass = 'cg-grade-' + data.grade.toLowerCase().replace('+', 'p');
            const barColor = data.overall_score >= 0.7 ? '#00dd77' : data.overall_score >= 0.5 ? '#ddaa22' : '#ff4444';
            
            let html = `
                <div style="text-align: center; padding: 8px 0;">
                    <span class="cg-score-badge ${gradeClass}">${data.grade} — ${Math.round(data.overall_score * 100)}%</span>
                </div>
                <div style="margin-top: 8px;">
                    <div class="cg-dimension-row"><span>Truth</span><span>${Math.round(data.scores.truth * 100)}%</span></div>
                    <div class="cg-dimension-bar"><div class="cg-dimension-fill" style="width:${data.scores.truth*100}%;background:${barColor}"></div></div>
                    <div class="cg-dimension-row"><span>Clarity</span><span>${Math.round(data.scores.clarity * 100)}%</span></div>
                    <div class="cg-dimension-bar"><div class="cg-dimension-fill" style="width:${data.scores.clarity*100}%;background:${barColor}"></div></div>
                    <div class="cg-dimension-row"><span>Usefulness</span><span>${Math.round(data.scores.usefulness * 100)}%</span></div>
                    <div class="cg-dimension-bar"><div class="cg-dimension-fill" style="width:${data.scores.usefulness*100}%;background:${barColor}"></div></div>
                    <div class="cg-dimension-row"><span>Constraints</span><span>${data.constraints_passed || '7/7'}</span></div>
                </div>
                <p style="font-size: 12px; color: #666; margin-top: 8px;">${data.recommendation}</p>
            `;
            resultDiv.innerHTML = html;
            resultDiv.style.display = 'block';
            
        } catch (err) {
            resultDiv.innerHTML = '<p style="color: #ff4444; font-size: 13px;">Error connecting to CoherenceGraph. Please try again.</p>';
            resultDiv.style.display = 'block';
        } finally {
            btn.disabled = false;
            btn.textContent = 'Score Coherence (Free)';
        }
    });
})();
"""
    return Response(content=js_code, media_type="application/javascript")
