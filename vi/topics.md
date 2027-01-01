---
layout: page
lang: vi
ref: topics
title: Chủ đề
permalink: /vi/topics/
description: "Xem bài viết theo chủ đề: các chủ đề chính trước, sau đó là các chủ đề khác."
redirect_from:
  - /vi/tags/
---

Bài viết được nhóm theo chủ đề: các chủ đề chính hiện trước, sau đó là các chủ đề khác. Chọn một chủ đề để xem các bài viết cùng chủ đề.

{% comment %}
  Nil-safe like the topic layout: the collection may be undefined in the
  upstream `_config_theme-dev.yml` CI build.
{% endcomment %}
{% assign vi_topics_source = site.vi_posts %}
{% if vi_topics_source == nil %}
{% assign vi_topics_source = "" | split: "" %}
{% endif %}
{% comment %}
  Data-driven index (#344): every topic with at least one published post
  renders — no hardcoded list. Pillars (`pillar: true`) come first by
  `order` (zero-padded so the string sort stays numeric); every other topic
  follows under "Chủ đề khác" sorted by the localized label, never the raw
  key. Labels, slugs and descriptions resolve from `_data/topic_labels.yml`;
  unknown keys degrade to the canonical key with no description.
{% endcomment %}
{% assign vi_topic_names = vi_topics_source | map: "topics" | join: "," | split: "," | uniq | sort %}
{% assign index_pillar_keys = "" | split: "" %}
{% assign index_more_keys = "" | split: "" %}
{% for index_key in vi_topic_names %}
{% assign index_entry = site.data.topic_labels[index_key] %}
{% assign index_label = index_entry.vi | default: index_key %}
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
{% assign index_posts = vi_topics_source | where_exp: "post", "post.topics contains index_topic" | sort: "date" | reverse %}
{% comment %}
  No singular/plural branch needed (#149): Vietnamese nouns do not
  inflect, so "1 bài" and "N bài" below are both correct.
{% endcomment %}
{% assign index_entry = site.data.topic_labels[index_topic] %}
{% assign index_label = index_entry.vi | default: index_topic %}
{% assign index_slug = index_entry.slug_vi | default: index_topic %}
{% assign index_desc = index_entry.description_vi | default: "" %}
  <li>
    <a class="topic-chip" href="{{ '/vi/topics/' | append: index_slug | append: '/' | relative_url }}">{{ index_label | escape }}</a>
    <span class="topic-index__count">{{ index_posts | size }} bài</span>
    {%- if index_desc != "" -%}
    <span class="topic-index__desc">{{ index_desc | escape }}</span>
    {%- endif -%}
  </li>
{% endfor %}
</ul>
{% if index_more_keys.size > 0 %}
<h2 class="topic-index__subheading">Chủ đề khác</h2>
<ul class="topic-index">
{% for index_sort_key in index_more_keys %}
{% assign index_parts = index_sort_key | split: "|" %}
{% assign index_topic = index_parts[1] %}
{% assign index_posts = vi_topics_source | where_exp: "post", "post.topics contains index_topic" | sort: "date" | reverse %}
{% assign index_entry = site.data.topic_labels[index_topic] %}
{% assign index_label = index_entry.vi | default: index_topic %}
{% assign index_slug = index_entry.slug_vi | default: index_topic %}
{% assign index_desc = index_entry.description_vi | default: "" %}
  <li>
    <a class="topic-chip" href="{{ '/vi/topics/' | append: index_slug | append: '/' | relative_url }}">{{ index_label | escape }}</a>
    <span class="topic-index__count">{{ index_posts | size }} bài</span>
    {%- if index_desc != "" -%}
    <span class="topic-index__desc">{{ index_desc | escape }}</span>
    {%- endif -%}
  </li>
{% endfor %}
</ul>
{% endif %}
