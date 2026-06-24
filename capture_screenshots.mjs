import { spawn } from "node:child_process";
import fs from "node:fs/promises";
import http from "node:http";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require("C:/Users/catkin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright");

const outDir = "D:/02resoure/09code/wardrobe_user/report_screenshots";
const chrome = "C:/Program Files/Google/Chrome/Application/chrome.exe";

async function ensureDir(path) {
  await fs.mkdir(path, { recursive: true });
}

function waitFor(url, timeoutMs = 90000) {
  const started = Date.now();
  return new Promise((resolve, reject) => {
    const attempt = () => {
      const req = http.get(url, (res) => {
        res.resume();
        if (res.statusCode && res.statusCode < 500) resolve();
        else retry();
      });
      req.on("error", retry);
      req.setTimeout(3000, () => {
        req.destroy();
        retry();
      });
    };
    const retry = () => {
      if (Date.now() - started > timeoutMs) reject(new Error(`Timed out waiting for ${url}`));
      else setTimeout(attempt, 1000);
    };
    attempt();
  });
}

function startUserServer() {
  return spawn("npm.cmd", ["run", "serve", "--", "--host", "127.0.0.1"], {
    cwd: "D:/02resoure/09code/wardrobe_user/wardrobe_user",
    shell: true,
    windowsHide: true,
    stdio: "ignore",
  });
}

async function shot(page, url, name, wait = 1500) {
  await page.goto(url, { waitUntil: "networkidle", timeout: 45000 }).catch(async () => {
    await page.goto(url, { waitUntil: "domcontentloaded", timeout: 45000 });
  });
  await page.waitForTimeout(wait);
  await page.screenshot({ path: `${outDir}/${name}.png`, fullPage: true });
}

async function main() {
  await ensureDir(outDir);
  const userProc = startUserServer();
  try {
    await waitFor("http://127.0.0.1:7070/", 120000);
    await waitFor("http://127.0.0.1:7071/", 30000);

    const browser = await chromium.launch({
      headless: true,
      executablePath: chrome,
    });
    const page = await browser.newPage({ viewport: { width: 1366, height: 900 }, deviceScaleFactor: 1 });

    await shot(page, "http://127.0.0.1:7070/#/", "01_user_home");
    await shot(page, "http://127.0.0.1:7070/#/register", "02_user_register");
    await page.locator("input").nth(0).fill("凌梓贺").catch(() => {});
    await page.locator("input").nth(1).fill("123456").catch(() => {});
    await page.locator("input").nth(2).fill("2408010217").catch(() => {});
    await page.locator("input").nth(3).fill("广东省广州市").catch(() => {});
    await page.screenshot({ path: `${outDir}/03_user_register_student_id.png`, fullPage: true });
    await shot(page, "http://127.0.0.1:7070/#/login", "04_user_login");
    await shot(page, "http://127.0.0.1:7070/#/cart", "05_user_cart_auth");
    await shot(page, "http://127.0.0.1:7070/#/order", "06_user_order_auth");
    await shot(page, "http://127.0.0.1:7071/#/login", "07_admin_login");
    await shot(page, "http://127.0.0.1:7071/#/home", "08_admin_home_auth");
    await shot(page, "http://127.0.0.1:7071/#/clothes", "09_admin_clothes_auth");

    await browser.close();
  } finally {
    userProc.kill();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
