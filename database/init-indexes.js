// Run automatically by the MongoDB container, or manually: mongosh seo database/init-indexes.js
db = db.getSiblingDB('seo')
db.analyses.createIndex({ createdAt: -1 })
db.analyses.createIndex({ targetUrl: 1, createdAt: -1 })
db.issueStatus.createIndex({ target: 1 })
