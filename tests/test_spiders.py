import os

import pytest
from pytest_mock import mocker
from scrapy.exceptions import DropItem
from scrapy.http import TextResponse
from ai_article_scraper.items import AiArticleScraperItem
from ai_article_scraper.spiders.ap_news import ApNewsSpider
from ai_article_scraper.pipelines import AiArticleScraperPipeline
from ai_article_scraper.pipelines import CSVOutputPipeline
from ai_article_scraper.pipelines import EmailPipeline

class TestApNewsSpider:
    def setup_method(self):
        self.spider = ApNewsSpider()

    def test_parse_yields_items(self):
        fake_html = b"<html><body></body></html>"
        response = TextResponse(url="https://apnews.com", body=fake_html)
        items = list(self.spider.parse(response))
        assert all(isinstance(item, AiArticleScraperItem) for item in items)

    def test_pipeline_drops_non_ai_items(self):
        pipeline = AiArticleScraperPipeline()
        item_with_ai = AiArticleScraperItem(title="AI in News", content="Content about AI")
        item_with_ai_in_content_only = AiArticleScraperItem(title="Breaking News", content="New developments in AI research.")
        item_without_ai = AiArticleScraperItem(title="News", content="Content without artificial intelligence")

        # Should not raise an exception for items containing "AI"
        assert pipeline.process_item(item_with_ai, self.spider) == item_with_ai
        assert pipeline.process_item(item_with_ai_in_content_only, self.spider) == item_with_ai_in_content_only

        # Should raise DropItem for items not containing "AI"
        with pytest.raises(DropItem):
            pipeline.process_item(item_without_ai, self.spider)

    def test_csv_output_pipeline(self, tmp_path):
        output_file = tmp_path / "output.csv"
        pipeline = CSVOutputPipeline(output_path=str(output_file))
        pipeline.open_spider(self.spider)

        item = AiArticleScraperItem(title="AI in News", content="Content about AI")
        pipeline.process_item(item, self.spider)
        pipeline.close_spider(self.spider)

        output_content = output_file.read_text()
        assert "title,content" in output_content
        assert "AI in News" in output_content
        assert "Content about AI" in output_content

    def test_email_pipeline(self, mocker):
        mocker.patch.dict(os.environ, {"RECIPIENT_EMAIL": "test@example.com"})
        mock_send_email = mocker.patch.object(EmailPipeline, 'send_email')
        pipeline = EmailPipeline()

        item = AiArticleScraperItem(title="AI in News", content="Content about AI")
        pipeline.process_item(item, self.spider)

        mock_send_email.assert_called_once_with(
            subject="New AI Article: AI in News",
            body="Title: AI in News\nContent: Content about AI"
        )
        assert mock_send_email.call_args[1]['subject'] == "New AI Article: AI in News"
        assert mock_send_email.call_args[1]['body'] == "Title: AI in News\nContent: Content about AI"