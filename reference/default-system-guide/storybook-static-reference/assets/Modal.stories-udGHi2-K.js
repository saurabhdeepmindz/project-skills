import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{t}from"./react-C7Icd8fu.js";import{a as n}from"./iframe-cIqYvEvn.js";import{a as r,c as i,i as a,n as o,s,t as c}from"./Modal-DdNDr7nk.js";function l({size:e}){let[t,n]=(0,d.useState)(!1);return(0,u.jsxs)(u.Fragment,{children:[(0,u.jsx)(i,{onClick:()=>n(!0),children:`Open dialog`}),(0,u.jsx)(o,{open:t,onClose:()=>n(!1),title:`Deactivate user`,size:e,footer:(0,u.jsxs)(u.Fragment,{children:[(0,u.jsx)(i,{variant:`secondary`,outline:!0,onClick:()=>n(!1),children:`Cancel`}),(0,u.jsx)(i,{variant:`danger`,children:`Deactivate`})]}),children:(0,u.jsx)(r,{label:`Reason`,hint:`Required for the audit log`})})]})}var u,d,f,p,m,h,g,_,v;function y(){return(y=e((()=>{u=n(),d=t(),s(),a(),c(),{expect:f,userEvent:p,within:m}=__STORYBOOK_MODULE_TEST__,h={title:`Components/Modal`,component:o,parameters:{layout:`padded`}},g={args:{open:!1,onClose:()=>void 0,title:`Deactivate user`,children:null},render:()=>(0,u.jsx)(l,{}),play:async({canvasElement:e})=>{let t=m(e).getByRole(`button`,{name:`Open dialog`});await p.click(t);let n=m(document.body).getByRole(`dialog`,{name:`Deactivate user`});await f(n).toBeVisible(),await p.keyboard(`{Escape}`),await f(t).toHaveFocus()}},_={args:{open:!1,onClose:()=>void 0,title:`Large`,children:null},render:()=>(0,u.jsx)(l,{size:`lg`})},v=[`Default`,`Large`],g.parameters={...g.parameters,docs:{...g.parameters?.docs,source:{originalSource:`{
  args: {
    open: false,
    onClose: () => undefined,
    title: 'Deactivate user',
    children: null
  },
  render: () => <Demo />,
  play: async ({
    canvasElement
  }) => {
    const opener = within(canvasElement).getByRole('button', {
      name: 'Open dialog'
    });
    await userEvent.click(opener);
    const dialog = within(document.body).getByRole('dialog', {
      name: 'Deactivate user'
    });
    await expect(dialog).toBeVisible();
    await userEvent.keyboard('{Escape}');
    await expect(opener).toHaveFocus();
  }
}`,...g.parameters?.docs?.source}}},_.parameters={..._.parameters,docs:{..._.parameters?.docs,source:{originalSource:`{
  args: {
    open: false,
    onClose: () => undefined,
    title: 'Large',
    children: null
  },
  render: () => <Demo size="lg" />
}`,..._.parameters?.docs?.source}}}})))()}y();export{g as Default,_ as Large,v as __namedExportsOrder,h as default};