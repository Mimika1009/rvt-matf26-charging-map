import { readdir, readFile } from "node:fs/promises";
import { execFileSync } from "node:child_process";
import { S3Client, PutObjectCommand } from "@aws-sdk/client-s3";

const BUCKET = "ev-chargers-web-local";
const CONTENT_TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css" };
const s3 = new S3Client({ forcePathStyle: true });

// Discover the API ID after deployment; MiniStack can change it on restart.
const info = execFileSync("serverless", ["info", "--stage", "local"], {
  encoding: "utf8",
  env: { ...process.env, FORCE_COLOR: "0" },
});
const match = info.match(/https?:\/\/([a-z0-9-]+)\.execute-api\.localhost(?:\.localstack\.cloud)?:4566/);
if (!match) {
  throw new Error("API nije pronađen. Proverite deploy pomoću npm run info.");
}
const api = `http://${match[1]}.execute-api.localhost:4566`;

for (const file of await readdir("web")) {
  const extension = file.slice(file.lastIndexOf("."));
  await s3.send(new PutObjectCommand({
    Bucket: BUCKET,
    Key: file,
    Body: await readFile(`web/${file}`),
    ContentType: CONTENT_TYPES[extension] ?? "application/octet-stream",
  }));
  console.log("Uploaded", file);
}

console.log(`\nOtvorite: http://${BUCKET}.s3-website.localhost:4566/index.html?api=${encodeURIComponent(api)}`);
