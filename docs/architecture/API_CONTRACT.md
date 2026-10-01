# MERIS API Contract

## Purpose

This document defines how the MERIS frontend, backend,
AI layer and C++ engine communicate.

---

# Query API

## Endpoint

POST /api/query

## Request

```json
{
  "query": "average temperature between 500 and 1000 dbar"
}