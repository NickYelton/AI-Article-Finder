import scrapy
from ai_article_scraper.items import AiArticleScraperItem
from scrapy.exceptions import DropItem


class ApNewsSpider(scrapy.Spider):
    name = "ap_news"
    allowed_domains = ["apnews.com"]
    start_urls = ["https://apnews.com/technology"]

    def parse(self, response):
        articles = response.css(".PageListStandardH")
        for article in articles:
            item = AiArticleScraperItem()
            item["title"] = article.css("span.PagePromoContentIcons-text::text").get()
            item["url"] = article.css("a::attr(href)").get()
            item["content"] = article.css("span.PagePromoContentIcons-text::text").get()
            yield item
