# ADR 0003 — Projection contract

## Decision

This repository is the terminology authority. The Healthcare Intelligence Platform loads a JSON projection only after validation against `schemas/hip_projection.schema.json`. Neither package imports the other.

## Why

A shared schema keeps the licence boundary at a file header and mirrors the existing `VectorIndex` port pattern: a small contract, two implementations free to change behind it.

## Status

Accepted.
