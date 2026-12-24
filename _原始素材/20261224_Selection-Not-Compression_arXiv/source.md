---
title: Selection, Not Compression: Adaptive Context Management for Embodied Agents in Long-Horizon Manipulation
url: https://arxiv.org/abs/2612.39037v1
author: Jiaji Rao; Shengbang Liu; Yixian Zhang; Xinyu Shi; Chang Ge; Yuyang Yan; Yufan Chen; Zhilong Wan; Wenbo Li; Wenhao Tang; Yang Zhao; Gongyue Teng; Feng Gao; Ziyu Xiong; Guanghui Ren; Maoqing Yao; Yu Wang; Wenbo Ding; Chao Yu
date_published: 2026-12-23
fetched_at: 2026-12-24 19:00
extractor: trafilatura 2.4.0
coverage: 完整
---

# Selection, Not Compression: Adaptive Context Management for Embodied Agents in Long-Horizon Manipulation

Computer Science > Robotics
  [Submitted on 23 Dec 2026]
Title:Selection, Not Compression: Adaptive Context Management for Embodied Agents in Long-Horizon Manipulation
View PDF HTML (experimental)
            Abstract:Embodied agents powered by foundation models have become a mainstream paradigm for generalizable robotic manipulation. However, long-horizon manipulation accumulates redundant multimodal context, causing prohibitive token costs, high latency, and degraded task performance. Existing context management methods for LLM agents rely on compression to preserve broad history for open-ended future requests. In contrast, embodied agents execute a fixed physical task requiring only sparse task-critical cues, for which summarization incurs unnecessary latency and information distortion. To this end, we introduce Selective Key Information Management (SKIM), an adaptive framework that constructs compact decision states for frozen embodied agents. Rather than compressing full trajectories, SKIM independently scores visual observations, textual plans, action feedback, and experience memory to select key records via cumulative score coverage thresholds. Beyond a training-free core, a lightweight reinforcement learning policy further adjusts these thresholds at each step across tasks and critical execution stages. Empirically, SKIM reduces input tokens by 53.0% and latency by 24.4% while improving average success rates by 8.3 percentage points on long-horizon simulation tasks, and raises real-world average success from 58.3% to 71.7% with 73.0% fewer input tokens and 55.0% lower latency, demonstrating efficient and scalable long-horizon manipulation.
    
Additional Features
References & Citations
    
    Loading...
Bibliographic and Citation Tools
            Bibliographic Explorer (What is the Explorer?)
          
            Connected Papers (What is Connected Papers?)
          
            Litmaps (What is Litmaps?)
          
            scite Smart Citations (What are Smart Citations?)
          
Code, Data and Media Associated with this Article
            alphaXiv (What is alphaXiv?)
          
            CatalyzeX Code Finder for Papers (What is CatalyzeX?)
          
            DagsHub (What is DagsHub?)
          
            Gotit.pub (What is GotitPub?)
          
            Hugging Face (What is Huggingface?)
          
            ScienceCast (What is ScienceCast?)
          
Demos
Recommenders and Search Tools
              Influence Flower (What are Influence Flowers?)
            
              CORE Recommender (What is CORE?)
            
arXivLabs: experimental projects with community collaborators
arXivLabs is a framework that allows collaborators to develop and share new arXiv features directly on our website.
Both individuals and organizations that work with arXivLabs have embraced and accepted our values of openness, community, excellence, and user data privacy. arXiv is committed to these values and only works with partners that adhere to them.
Have an idea for a project that will add value for arXiv's community? Learn more about arXivLabs.
