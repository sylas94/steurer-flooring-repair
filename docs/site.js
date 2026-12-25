(function(){
  var m=document.querySelector('.menu'),n=document.querySelector('.nav');
  m.addEventListener('click',function(){var o=n.classList.toggle('open');m.setAttribute('aria-expanded',o);m.textContent=o?'Close':'Menu';});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&n.classList.contains('open')){m.click();m.focus();}});

  document.querySelectorAll('.filters button').forEach(function(b){b.addEventListener('click',function(){
    document.querySelectorAll('.filters button').forEach(function(x){x.setAttribute('aria-pressed',x===b);});
    document.querySelectorAll('.gal figure').forEach(function(f){f.hidden=b.value!=='all'&&f.dataset.t.split(' ').indexOf(b.value)<0;});
  });});

  var f=document.getElementById('estimate-form');
  if(!f)return;
  var q=new URLSearchParams(location.search);
  ['job','floor'].forEach(function(k){var s=f.elements[k],v=q.get(k);if(v)[].forEach.call(s.options,function(o){if(o.text===v)s.value=o.value;});});
  f.addEventListener('submit',function(e){
    e.preventDefault();
    var d=new FormData(f),email=e.submitter&&e.submitter.value==='email';
    var msg=['Hi '+f.dataset.first+', I would like a flooring estimate.','Name: '+d.get('name'),'Town: '+d.get('town'),'Job: '+d.get('job'),'Floor: '+d.get('floor')];
    if(d.get('size'))msg.push('Size: '+d.get('size'));
    msg.push('Details: '+d.get('details'));msg=msg.join('\n');
    var b=encodeURIComponent(msg),box=f.querySelector('.sent');
    box.hidden=false;box.querySelector('pre').textContent=msg;
    location.href=email?'mailto:'+f.dataset.email+'?subject='+encodeURIComponent('Flooring estimate, '+d.get('town'))+'&body='+b:'sms:'+f.dataset.tel+'?&body='+b;
  });
  f.querySelector('.copy').addEventListener('click',function(){
    var c=this;navigator.clipboard.writeText(f.querySelector('.sent pre').textContent).then(function(){c.textContent='Copied';setTimeout(function(){c.textContent='Copy message';},2000);});
  });
})();
