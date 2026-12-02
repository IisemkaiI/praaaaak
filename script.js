(function(){
  'use strict';

  // --- 1. Генерация карточек товаров ---
  var data = [
    {title:'Молоко',image:'https://static.tildacdn.com/tila6339-6434-4363-b664-646131306330/photo.png',alt:'Чашка горячего кофе с молочной пеной',items:['Молоко для кофе — пример','Молоко классическое — пример','Молоко бариста — пример','Молоко безлактозное — пример']},
    {title:'Сливки',image:'https://static.tildacdn.com/tila6562-3463-4331-a662-646539366130/photo.png',alt:'Десерт тирамису со сливочным кремом',items:['Сливки для кофе — пример','Сливки классические — пример','Сливки высокой жирности — пример','Сливки порционные — пример']},
    {title:'Сиропы для кофе',image:'https://static.tildacdn.com/tila6335-6333-4136-a636-616632343332/photo.png',alt:'Бутылочки фруктовых сиропов с ягодами',items:['Сироп ванильный — пример','Сироп карамельный — пример','Сироп ореховый — пример','Сироп ягодный — пример']},
    {title:'Растительное молоко',image:'https://static.tildacdn.com/tila6431-3637-4633-b630-616631636130/photo.png',alt:'Миска овсяного молока с овсяными хлопьями',items:['Напиток овсяный — пример','Напиток миндальный — пример','Напиток соевый — пример','Напиток кокосовый — пример']},
    {title:'Десерты',image:'https://static.tildacdn.com/tila3362-3164-4136-a631-643439376232/photo.png',alt:'Ассорти пончиков в коробке',items:['Пончики — пример','Тирамису — пример','Десерт к кофе — пример']},
    {title:'Топпинги',image:'https://static.tildacdn.com/tila3639-3630-4835-a231-653539326631/photo.png',alt:'Кофе с карамельным топпингом',items:['Топпинг карамельный — пример','Топпинг шоколадный — пример']}
  ];

  var catalog = document.getElementById('vb-k4m-products');
  if (catalog) {
    data.forEach(function(group){
      var card = document.createElement('article');
      card.className = 'vb-k4m-category';
      var heading = document.createElement('h3');
      heading.textContent = group.title;
      card.appendChild(heading);

      group.items.forEach(function(name){
        var row = document.createElement('div');
        row.className = 'vb-k4m-product';
        
        var img = document.createElement('img');
        img.src = group.image;
        img.alt = group.alt;
        img.loading = 'lazy';
        
        var title = document.createElement('b');
        title.textContent = name;
        
        var meta = document.createElement('span');
        meta.className = 'vb-k4m-meta';
        meta.textContent = 'Бренд: Милком / Объём: 1 л';
        
        var price = document.createElement('span');
        price.className = 'vb-k4m-price';
        price.textContent = 'Цена по запросу';
        
        var link = document.createElement('a');
        link.className = 'vb-k4m-btn';
        link.href = '#contacts';
        link.textContent = 'Заказать';
        
        row.append(img, title, meta, price, link);
        card.appendChild(row);
      });
      catalog.appendChild(card);
    });
  }

  // --- 2. Обработка формы обратной связи ---
  var form = document.getElementById('leadForm');
  if (form) {
    form.addEventListener('submit', function(e) {
      e.preventDefault();
      var btn = form.querySelector('button[type="submit"]');
      
      btn.textContent = 'Отправка...';
      btn.disabled = true;

      // Имитация отправки (задержка 1 секунда)
      setTimeout(function() {
        form.innerHTML = 
          '<div style="text-align: center; padding: 40px 0;">' +
            '<svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#a45e35" stroke-width="2" style="margin: 0 auto 16px;">' +
              '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>' +
              '<polyline points="22 4 12 14.01 9 11.01"/>' +
            '</svg>' +
            '<h3 style="margin-bottom: 8px;">Спасибо за заявку!</h3>' +
            '<p style="color: var(--text-muted); font-size: 14px;">Анна Дмитриевна свяжется с вами в ближайшее время.</p>' +
          '</div>';
      }, 1000);
    });
  }

})();