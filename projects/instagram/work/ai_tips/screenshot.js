const puppeteer = require('puppeteer');

(async () => {
    console.log("Starting browser...");
    const browser = await puppeteer.launch({ headless: "new" });
    const page = await browser.newPage();
    
    // 4:5 비율
    await page.setViewport({ width: 1080, height: 1350, deviceScaleFactor: 1 });
    
    const fileUrl = 'file:///Users/hejjoon/Workspace/osdn_codex/projects/instagram/work/ai_tips/cards.html';
    console.log(`Navigating to ${fileUrl}`);
    await page.goto(fileUrl, { waitUntil: 'networkidle0' });

    for (let i = 1; i <= 9; i++) {
        const element = await page.$(`#card-${i}`);
        if (element) {
            const outPath = `/Users/hejjoon/Workspace/osdn_codex/projects/instagram/work/ai_tips/card_${i}.png`;
            await element.screenshot({ path: outPath });
            console.log(`Saved ${outPath}`);
        } else {
            console.log(`Card ${i} not found.`);
        }
    }
    
    await browser.close();
    console.log("Done!");
})();
