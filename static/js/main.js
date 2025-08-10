$(function () {
  // Like button click handler
  $('.like-btn').on('click', function () {
    const btn = $(this);
    const article = btn.data('article');
    const article_id = article.url; // using URL as id

    $.ajax({
      method: 'POST',
      url: '/like',
      contentType: 'application/json',
      data: JSON.stringify({
        article_id: article_id,
        title: article.title,
        url: article.url,
        source: article.source && article.source.name ? article.source.name : article.source,
        published_at: article.publishedAt || article.published_at
      }),
      success: function (resp) {
        if (resp.liked) {
          btn.addClass('btn-danger').removeClass('btn-outline-danger');
          btn.find('.like-text').text('♥');
        } else {
          btn.addClass('btn-outline-danger').removeClass('btn-danger');
          btn.find('.like-text').text('❤');
        }
      },
      error: function (xhr) {
        if (xhr.status === 401) {
          window.location = '/login';
        } else {
          alert('Could not like article (try again).');
        }
      }
    });
  });

  // Optional: search autocomplete / ajax
  $('#searchForm input[name="q"]').on('input', function () {
    // you can add live suggestions with /api/search
  });
});
