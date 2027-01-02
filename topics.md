---
layout: page
lang: en
ref: topics
title: Topics
permalink: /topics/
description: "Browse posts by topic, from backend production and AI agents to everyday life."
redirect_from:
  - /tags/
---

Posts are grouped by topic: curated pillars first, then more topics. Pick a topic to see its posts.

{% comment %}
  Data-driven index (#344): every topic with at least one published post
  renders — no hardcoded list. Pillars (`pillar: true`) come first by
  `order` (zero-padded so the string sort stays numeric); every other topic
  follows under "More topics" sorted by the localized label, never the raw
  key. Labels, slugs and descriptions resolve from `_data/topic_labels.yml`;
  unknown keys degrade to the canonical key with no description.
{% endcomment %}
{% assign index_pillar_keys = "" | split: "" %}
{% assign index_more_keys = "" | split: "" %}
{% assign index_topic_names = site.posts | map: "topics" | join: "," | split: "," | uniq | sort %}
{% for index_key in index_topic_names %}
{% assign index_entry = site.data.topic_labels[index_key] %}
{% assign index_label = index_entry.en | default: index_key %}
{% if index_entry.pillar == true %}
{% assign index_order = index_entry.order | default: 999 %}
{% assign index_pad = "000" | append: index_order | slice: -3, 3 %}
{% assign index_sort_key = index_pad | append: "|" | append: index_label | append: "|" | append: index_key %}
{% assign index_pillar_keys = index_pillar_keys | push: index_sort_key %}
{% else %}
{% assign index_sort_key = index_label | append: "|" | append: index_key %}
{% assign index_more_keys = index_more_keys | push: index_sort_key %}
{% endif %}
{% endfor %}
{% assign index_pillar_keys = index_pillar_keys | sort %}
{% assign index_more_keys = index_more_keys | sort %}
<ul class="topic-index">
{% for index_sort_key in index_pillar_keys %}
{% assign index_parts = index_sort_key | split: "|" %}
{% assign index_topic = index_parts[2] %}
{% assign index_posts = site.posts | where_exp: "post", "post.topics contains index_topic" | sort: "date" | reverse %}
{% assign index_entry = site.data.topic_labels[index_topic] %}
{% assign index_label = index_entry.en | default: index_topic %}
{% assign index_slug = index_entry.slug_en | default: index_topic %}
{% assign index_desc = index_entry.description_en | default: "" %}
  <li>
    <a class="topic-chip" href="{{ '/topics/' | append: index_slug | append: '/' | relative_url }}">{{ index_label | escape }}</a>
    <span class="topic-index__count">{{ index_posts | size }} post{% if index_posts.size != 1 %}s{% endif %}</span>
    {%- if index_desc != "" -%}
    <span class="topic-index__desc">{{ index_desc | escape }}</span>
    {%- endif -%}
  </li>
{% endfor %}
</ul>
{% if index_more_keys.size > 0 %}
<h2 class="topic-index__subheading">More topics</h2>
<ul class="topic-index">
{% for index_sort_key in index_more_keys %}
{% assign index_parts = index_sort_key | split: "|" %}
{% assign index_topic = index_parts[1] %}
{% assign index_posts = site.posts | where_exp: "post", "post.topics contains index_topic" | sort: "date" | reverse %}
{% assign index_entry = site.data.topic_labels[index_topic] %}
{% assign index_label = index_entry.en | default: index_topic %}
{% assign index_slug = index_entry.slug_en | default: index_topic %}
{% assign index_desc = index_entry.description_en | default: "" %}
  <li>
    <a class="topic-chip" href="{{ '/topics/' | append: index_slug | append: '/' | relative_url }}">{{ index_label | escape }}</a>
    <span class="topic-index__count">{{ index_posts | size }} post{% if index_posts.size != 1 %}s{% endif %}</span>
    {%- if index_desc != "" -%}
    <span class="topic-index__desc">{{ index_desc | escape }}</span>
    {%- endif -%}
  </li>
{% endfor %}
</ul>
{% endif %}
